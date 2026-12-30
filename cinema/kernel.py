"""Kaggle の無料GPU（T4 x2）で映画風クリップを作る。cinema/run.py が SPEC を埋めて送る。
モデル: Wan 2.2 T2V A14B（Apache-2.0）の Q4 量子化版 + 4ステップ化 LoRA（Apache-2.0）。"""
import gc, json, os, subprocess, sys, time

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")  # 空きメモリの断片化を防ぐ（torch より先に設定）

SPEC = json.loads(r'''__SPEC__''')
HIGH = "HighNoise/Wan2.2-T2V-A14B-HighNoise-Q4_K_M.gguf"
LOW = "LowNoise/Wan2.2-T2V-A14B-LowNoise-Q4_K_M.gguf"
LORA = "wan2.2_t2v_A14b_{}_noise_lora_rank64_lightx2v_4step_1217.safetensors"
BASE = "Wan-AI/Wan2.2-T2V-A14B-Diffusers"
DEV = ("cuda:0", "cuda:1")
SIZES = {"16:9": (832, 480), "9:16": (480, 832)}


def save_memory(pieces=8):
    """T4（14.5GB）に収めるため、位置ごとに独立な計算（正規化・足し込み・FFN）を小分けにする。結果は変わらない。"""
    import torch
    from diffusers.models.transformers.transformer_wan import WanTransformerBlock

    def forward(self, hidden_states, encoder_hidden_states, temb, rotary_emb):
        x = hidden_states.clone()
        sh, sc, g, csh, csc, cg = (self.scale_shift_table + temb.float()).chunk(6, dim=1)
        parts = x.chunk(pieces, dim=1)  # x の一部を指す（書き込むと x が変わる）

        a = self.attn1(torch.cat([(self.norm1(p.float()) * (1 + sc) + sh).type_as(p) for p in parts], dim=1),
                       None, None, rotary_emb)
        for p, q in zip(parts, a.chunk(pieces, dim=1)):
            p.copy_(p.float() + q * g)
        del a
        a = self.attn2(torch.cat([self.norm2(p.float()).type_as(p) for p in parts], dim=1),
                       encoder_hidden_states, None, None)
        x += a
        del a
        for p in parts:
            p.copy_(p.float() + self.ffn((self.norm3(p.float()) * (1 + csc) + csh).type_as(p)).float() * cg)
        return x

    WanTransformerBlock.forward = forward


def load_expert(gguf_path, subfolder, lora_path, dtype):
    from diffusers import GGUFQuantizationConfig, WanTransformer3DModel
    m = WanTransformer3DModel.from_single_file(
        gguf_path, config=BASE, subfolder=subfolder, torch_dtype=dtype,
        quantization_config=GGUFQuantizationConfig(compute_dtype=dtype))
    from diffusers import WanPipeline
    lora = WanPipeline.lora_state_dict(lora_path)
    m.load_lora_adapter(lora, prefix="transformer", adapter_name="fast")
    return m


def make_scheduler():
    """4ステップ LoRA が学習した時刻（1000, 937.5, 833.3, 625）をそのまま使う。"""
    from diffusers import FlowMatchEulerDiscreteScheduler

    class FourStep(FlowMatchEulerDiscreteScheduler):
        def set_timesteps(self, num_inference_steps=None, device=None, **kw):
            super().set_timesteps(sigmas=[1.0, 0.75, 0.5, 0.25], device=device)

    return FourStep(num_train_timesteps=1000, shift=5.0)


def encode(prompts):
    import torch
    from diffusers import WanPipeline
    from transformers import AutoTokenizer, UMT5EncoderModel
    te = UMT5EncoderModel.from_pretrained(BASE, subfolder="text_encoder", torch_dtype=torch.bfloat16)
    pipe = WanPipeline(tokenizer=AutoTokenizer.from_pretrained(BASE, subfolder="tokenizer"),
                       text_encoder=te, vae=None, scheduler=make_scheduler(), transformer=None, transformer_2=None)
    with torch.no_grad():
        out = [pipe.encode_prompt(p, do_classifier_free_guidance=False, device="cpu")[0].clone() for p in prompts]
    del pipe, te
    gc.collect()
    return out


def main():
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "diffusers==0.43.0", "transformers==5.27.1",
                           "accelerate==1.16.0", "peft==0.22.0", "gguf==0.19.0", "ftfy", "imageio", "imageio-ffmpeg"])
    import torch
    from accelerate.hooks import AlignDevicesHook, add_hook_to_module
    from diffusers import AutoencoderKLWan, WanPipeline
    from diffusers.utils import export_to_video
    from huggingface_hub import hf_hub_download as dl
    n = torch.cuda.device_count()
    print("GPU:", [torch.cuda.get_device_name(i) for i in range(n)], flush=True)
    if n < 2:
        raise SystemExit("GPU が2枚ありません。Kaggle で T4 x2 が使える状態か確認してください。")

    save_memory()
    look = SPEC.get("look", "")
    who = SPEC.get("character", "")
    embeds = encode([" ".join(x for x in (look, who, s["prompt"]) if x) for s in SPEC["shots"]])
    print("文章の読み取り 完了", flush=True)

    gg, lo = "QuantStack/Wan2.2-T2V-A14B-GGUF", "lightx2v/Wan2.2-Distill-Loras"
    dt = torch.float16
    high = load_expert(dl(gg, HIGH), "transformer", dl(lo, LORA.format("high")), dt).to(DEV[0])
    low = load_expert(dl(gg, LOW), "transformer_2", dl(lo, LORA.format("low")), dt).to(DEV[1])
    add_hook_to_module(low, AlignDevicesHook(execution_device=DEV[1], io_same_device=True))
    vae = AutoencoderKLWan.from_pretrained(BASE, subfolder="vae", torch_dtype=torch.float32)

    class Pipe(WanPipeline):
        # VAE は CPU に置いたままなので、計算場所を明示する
        _execution_device = property(lambda self: torch.device(DEV[0]))

    pipe = Pipe(tokenizer=None, text_encoder=None, vae=vae, scheduler=make_scheduler(),
                transformer=high, transformer_2=low, boundary_ratio=0.875)
    w, h = SIZES[SPEC.get("aspect", "16:9")]
    latents = []
    for i, (s, e) in enumerate(zip(SPEC["shots"], embeds)):
        t = time.time()
        frames = min(81, int(s.get("seconds", 5) * 16) // 4 * 4 + 1)
        latents.append(pipe(prompt_embeds=e.to(DEV[0], dt), width=w, height=h, num_frames=frames,
                            num_inference_steps=4, guidance_scale=1.0, guidance_scale_2=1.0, output_type="latent",
                            generator=torch.Generator("cpu").manual_seed(s.get("seed", SPEC.get("seed", 1) + i))).frames.cpu())
        peak = [round(torch.cuda.max_memory_allocated(d) / 2**30, 1) for d in range(n)] if "cuda" in DEV[0] else []
        print(f"場面{i + 1}: {time.time() - t:.0f}秒 / 最大メモリGB {peak}", flush=True)

    # 生成が全部終わってからモデルを降ろし、空いたGPUで映像に戻す（T4 のメモリ不足を避ける）
    pipe.transformer = pipe.transformer_2 = None
    del high, low
    gc.collect()
    torch.cuda.empty_cache()
    vae.to(DEV[0])
    vae.enable_tiling()
    for i, z in enumerate(latents):
        z = z.to(DEV[0], torch.float32)
        mean = torch.tensor(vae.config.latents_mean).view(1, -1, 1, 1, 1).to(z)
        std = torch.tensor(vae.config.latents_std).view(1, -1, 1, 1, 1).to(z)
        with torch.no_grad():
            v = vae.decode(z * std + mean, return_dict=False)[0]
        export_to_video(pipe.video_processor.postprocess_video(v, output_type="np")[0], f"shot{i + 1:02d}.mp4", fps=16, quality=9)
    print("完了", flush=True)


if __name__ == "__main__":
    main()
