"""使い方（cinema/README.md 参照）
  python3 cinema/run.py submit cinema/shots/<名前>.json   Kaggle へ送って生成を始める
  python3 cinema/run.py status <名前>                      進み具合
  python3 cinema/run.py fetch  <名前>                      受け取って1本につなぐ → build/cinema/<名前>/final.mp4"""
import json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build" / "cinema"


def api():
    from kagglesdk import KaggleClient
    # 本物の鍵は通信の仕組みが差し込む（環境の「ネットワークの鍵」api.kaggle.com）。ここは仮の値
    token = os.environ.get("KAGGLE_API_TOKEN", "KGAT_" + "0" * 32)
    return KaggleClient(api_token=token).kernels.kernels_api_client


def ref(name):
    user = os.environ.get("KAGGLE_USERNAME")
    if not user:
        sys.exit("環境変数 KAGGLE_USERNAME（Kaggle のユーザー名）を設定してください。")
    return f"{user}/cinema-{name}"


def load(path):
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    if not re.fullmatch(r"[a-z0-9-]+", spec["name"]):
        sys.exit("name は英小文字・数字・ハイフンだけにしてください。")
    if spec.get("aspect", "16:9") not in ("16:9", "9:16"):
        sys.exit("aspect は 16:9 か 9:16 です。")
    for s in spec["shots"]:
        if not 2 <= s.get("seconds", 5) <= 5:
            sys.exit("1場面は 2〜5 秒です。")
    return spec


def render_kernel(spec):
    # ASCII の JSON にし、Python の raw 文字列を壊す ' は \u0027 にする
    return (HERE / "kernel.py").read_text(encoding="utf-8").replace(
        "__SPEC__", json.dumps(spec).replace("'", "\\u0027"))


def submit(path):
    spec = load(path)
    from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest
    r = ApiSaveKernelRequest()
    r.slug, r.new_title = ref(spec["name"]), "cinema-" + spec["name"]
    r.text, r.language, r.kernel_type = render_kernel(spec), "python", "script"
    r.is_private = r.enable_gpu = r.enable_internet = True
    r.machine_shape = "NvidiaTeslaT4"  # T4 が2枚
    r.session_timeout_seconds = 3 * 3600  # 止まらなくなっても無料枠を使い切らない
    res = api().save_kernel(r)
    if res.error:
        sys.exit(f"Kaggle に断られました: {res.error}")
    print("送りました:", res.url)


def status(name):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelSessionStatusRequest
    r = ApiGetKernelSessionStatusRequest()
    r.user_name, r.kernel_slug = ref(name).split("/")
    res = api().get_kernel_session_status(r)
    print(res.status.name, res.failure_message or "")


def finish(folder, aspect):
    """つなぐ・24コマ化・1080p化・うっすら粒子（無音）。"""
    clips = sorted(Path(folder).glob("shot*.mp4"))
    if not clips:
        sys.exit("クリップがありません。Kaggle 側の記録を確認してください。")
    w, h = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    fx = (f"minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none,scale={w}:{h}:force_original_aspect_ratio=increase:"
          f"flags=lanczos,crop={w}:{h},unsharp=5:5:0.4,noise=alls=5:allf=t,setsar=1,format=yuv420p")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for c in clips:
        cmd += ["-i", str(c)]
    graph = ";".join(f"[{i}:v]{fx}[v{i}]" for i in range(len(clips)))
    graph += ";" + "".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1[v]"
    out = Path(folder, "final.mp4")
    subprocess.run(cmd + ["-filter_complex", graph, "-map", "[v]", "-c:v", "libx264", "-crf", "17",
                          "-movflags", "+faststart", str(out)], check=True)
    print(out)


def fetch(name):
    import requests
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
    out = BUILD / name
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("shot*.mp4"):
        old.unlink()
    r = ApiListKernelSessionOutputRequest()
    r.user_name, r.kernel_slug = ref(name).split("/")
    res = api().list_kernel_session_output(r)
    (out / "log.txt").write_text(res.log or "", encoding="utf-8")
    for f in res.files:
        if re.fullmatch(r"shot\d+\.mp4", f.file_name):
            d = requests.get(f.url, timeout=300)
            d.raise_for_status()
            (out / f.file_name).write_bytes(d.content)
    finish(out, load(HERE / "shots" / f"{name}.json").get("aspect", "16:9"))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("submit", "status", "fetch"):
        sys.exit(__doc__)
    cmd, arg = sys.argv[1:]
    {"submit": submit, "fetch": fetch, "status": status}[cmd](arg)
