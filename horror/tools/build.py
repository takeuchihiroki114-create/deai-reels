"""台本（scripts/<作品名>.md）から動画を組み立てる。

使い方: python3 tools/build.py scripts/真上の部屋.md [--bgm bgm/xxx.wav]
出力:   output/<作品名>/video.mp4 （作業ファイルは build/<作品名>/）
VOICEVOX エンジン（既定 http://127.0.0.1:50021）が必要。つながらなければ止まる。
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import score  # noqa: E402
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
FPS = 30
W, H = 1920, 1080
ENGINE = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"

AIVIS = os.environ.get("AIVIS_URL", "http://127.0.0.1:10101")   # AivisSpeech エンジン（VOICEVOX と同じ使い方）
# 話者（台本での名前 → スタイルID、クレジット表記、エンジン）
# 標準（オーナー決定）：語り＝AivisSpeech 阿井田 茂（Calm）、ほかの人物＝TANAKA など。VOICEVOX の声も残してある
SPEAKERS = {
    "語り": (497929760, "AivisSpeech:morioki", "aivis"),   # オーナー決定（2026-12-30 女性の声の聞き比べで2番）。前は 阿井田 茂 Calm 1310138977（`阿井田>` で使える）
    "トバリ": (118, "VOICEVOX:夜語トバリ", "voicevox"),
    "阿井田": (1310138977, "AivisSpeech:阿井田 茂", "aivis"),
    "管理人": (1628969216, "AivisSpeech:TANAKA", "aivis"),
    "TANAKA": (1628969216, "AivisSpeech:TANAKA", "aivis"),
    "隣人": (1628969216, "AivisSpeech:TANAKA", "aivis"),
    "父": (1628969216, "AivisSpeech:TANAKA", "aivis"),
    "祖父": (1628969216, "AivisSpeech:TANAKA", "aivis"),
    "お父さん": (1805828384, "AivisSpeech:ろてじん", "aivis"),
    "おじいさん": (1310138977, "AivisSpeech:阿井田 茂", "aivis"),
    "先輩": (1805828384, "AivisSpeech:ろてじん", "aivis"),
    "ろてじん": (1805828384, "AivisSpeech:ろてじん", "aivis"),
    "fumifumi": (606865152, "AivisSpeech:fumifumi", "aivis"),
    "立神": (87094656, "AivisSpeech:立神ケイ", "aivis"),
    "剣崎": (21, "VOICEVOX:剣崎雌雄", "voicevox"),
    "青山": (84, "VOICEVOX:青山龍星", "voicevox"),
    # 『言い伝えの三話』の登場人物（ホラーらしい声：低い・しわがれた・おびえた声）
    "長老": (391794336, "AivisSpeech:ろてじん（長老ボイス）", "aivis"),
    "声": (391794336, "AivisSpeech:ろてじん（長老ボイス）", "aivis"),          # 山から呼ぶ、祖父に似た声
    "いとこ": (33, "VOICEVOX:白上虎太郎", "voicevox"),                        # びくびく
    "父親": (53, "VOICEVOX:麒ヶ島宗麟", "voicevox"),
    "友人": (52, "VOICEVOX:雀松朱司", "voicevox"),
    "戸の声": (14, "VOICEVOX:冥鳴ひまり", "voicevox"),                      # 戸の向こうの女の声
    "区長": (1310138979, "AivisSpeech:阿井田 茂", "aivis"),                  # Heavy
    "先輩A": (11, "VOICEVOX:玄野武宏", "voicevox"),
    "役場": (21, "VOICEVOX:剣崎雌雄", "voicevox"),
    # 『山の神の日』の登場人物
    "祖母": (109, "VOICEVOX:東北イタコ", "voicevox"),
    "タカシ": (12, "VOICEVOX:白上虎太郎", "voicevox"),
    "タカシ小": (33, "VOICEVOX:白上虎太郎", "voicevox"),                     # びくびく
    "山の声": (88, "VOICEVOX:後鬼", "voicevox"),                             # 鬼ver.
    "母": (14, "VOICEVOX:冥鳴ひまり", "voicevox"),
    "叔母": (16, "VOICEVOX:九州そら", "voicevox"),
    "叔父": (53, "VOICEVOX:麒ヶ島宗麟", "voicevox"),
    "運転手": (21, "VOICEVOX:剣崎雌雄", "voicevox"),
    "妻": (2, "VOICEVOX:四国めたん", "voicevox"),
    "娘": (46, "VOICEVOX:小夜/SAYO", "voicevox"),
    "母電話": (14, "VOICEVOX:冥鳴ひまり", "voicevox"),                        # 電話ごし
    "叔母電話": (16, "VOICEVOX:九州そら", "voicevox"),
    # 『わらしの宿』の登場人物
    "大女将": (109, "VOICEVOX:東北イタコ", "voicevox"),
    "女将": (16, "VOICEVOX:九州そら", "voicevox"),
    "主人": (53, "VOICEVOX:麒ヶ島宗麟", "voicevox"),
    "番頭": (1310138979, "AivisSpeech:阿井田 茂", "aivis"),                  # Heavy
    "ミサキ": (14, "VOICEVOX:冥鳴ひまり", "voicevox"),
    "客の母": (8, "VOICEVOX:春日部つむぎ", "voicevox"),
    "客の子": (46, "VOICEVOX:小夜/SAYO", "voicevox"),
    "わらし": (71, "VOICEVOX:満別花丸", "voicevox"),                          # ささやき
    "棟梁": (21, "VOICEVOX:剣崎雌雄", "voicevox"),
    "医者": (52, "VOICEVOX:雀松朱司", "voicevox"),
    "客の父": (11, "VOICEVOX:玄野武宏", "voicevox"),
    "番頭電話": (1310138979, "AivisSpeech:阿井田 茂", "aivis"),             # 電話ごし
    "女将電話": (16, "VOICEVOX:九州そら", "voicevox"),                       # 電話ごし
    "姉": (8, "VOICEVOX:春日部つむぎ", "voicevox"),
    "姪": (46, "VOICEVOX:小夜/SAYO", "voicevox"),
    "カメラマン": (52, "VOICEVOX:雀松朱司", "voicevox"),
    # 『カワリ様』
    "村上": (21, "VOICEVOX:剣崎雌雄", "voicevox"),
    "村上電話": (21, "VOICEVOX:剣崎雌雄", "voicevox"),
    "タクミ": (12, "VOICEVOX:白上虎太郎", "voicevox"),
    "タクミ小": (33, "VOICEVOX:白上虎太郎", "voicevox"),                     # びくびく
    "タクミ電話": (33, "VOICEVOX:白上虎太郎", "voicevox"),
    "大野": (53, "VOICEVOX:麒ヶ島宗麟", "voicevox"),
    "佐伯": (52, "VOICEVOX:雀松朱司", "voicevox"),
    "戸井田": (391794336, "AivisSpeech:ろてじん（長老ボイス）", "aivis"),
    "和代": (16, "VOICEVOX:九州そら", "voicevox"),
    "和代電話": (16, "VOICEVOX:九州そら", "voicevox"),
    "大野の妻": (14, "VOICEVOX:冥鳴ひまり", "voicevox"),
    "神主電話": (11, "VOICEVOX:玄野武宏", "voicevox"),
    "拝み屋": (1310138979, "AivisSpeech:阿井田 茂", "aivis"),
    "警察": (84, "VOICEVOX:青山龍星", "voicevox"),
    "カワリ様": (88, "VOICEVOX:後鬼", "voicevox"),                         # 低く・すぐそばから
    "カワリ様電話": (88, "VOICEVOX:後鬼", "voicevox"),
    # 『継ぎ当て』
    "館長": (258599616, "AivisSpeech:MarkN", "aivis"),
    "杉浦": (497929760, "AivisSpeech:morioki", "aivis"),
    "沼田": (391794336, "AivisSpeech:ろてじん（長老ボイス）", "aivis"),
    "介護士": (1431611904, "AivisSpeech:まい", "aivis"),
    "大川": (417974880, "AivisSpeech:kokuren", "aivis"),
    "大川怯": (417974882, "AivisSpeech:kokuren", "aivis"),                  # Fear
    "作業員": (1937616896, "AivisSpeech:にせ", "aivis"),
    "沼田の娘": (1717361472, "AivisSpeech:みちのくあいり", "aivis"),
    "沼田の娘電話": (1717361472, "AivisSpeech:みちのくあいり", "aivis"),
    "老人": (1805828384, "AivisSpeech:ろてじん", "aivis"),
    "住職": (2029042368, "AivisSpeech:澤原 玄二郎", "aivis"),
    "刑事": (1628969216, "AivisSpeech:TANAKA", "aivis"),
    "堰の声": (88, "VOICEVOX:後鬼", "voicevox"),                           # 石の奥から
    "戸の外": (88, "VOICEVOX:後鬼", "voicevox"),                           # 戸ごし・膝の高さから
    # 『とある土地の五話』
    "漁師の息子": (417974880, "AivisSpeech:kokuren", "aivis"),
    "漁師のじいさん": (391794336, "AivisSpeech:ろてじん（長老ボイス）", "aivis"),
    # 『仕事の八話』
    "入居者の女性": (2110072449, "AivisSpeech:かりん", "aivis"),
    "依頼人の老人": (391794336, "AivisSpeech:ろてじん（長老ボイス）", "aivis"),
    "看護師": (808373281, "AivisSpeech:ほのか", "aivis"),
    "近所の奥さん": (808373283, "AivisSpeech:ほのか", "aivis"),
    "依頼人の男": (1275216064, "AivisSpeech:観測症", "aivis"),
    "女の人": (2110072449, "AivisSpeech:かりん", "aivis"),
    "担当の男性": (258599616, "AivisSpeech:MarkN", "aivis"),
    "母親": (808373283, "AivisSpeech:ほのか", "aivis"),
    "タクシーの客": (417974880, "AivisSpeech:kokuren", "aivis"),
    "刑事": (258599616, "AivisSpeech:MarkN", "aivis"),
    "おばあさん": (808373283, "AivisSpeech:ほのか", "aivis"),
    "電話の男": (87094656, "AivisSpeech:立神ケイ", "aivis"),
    "母親電話": (808373283, "AivisSpeech:ほのか", "aivis"),
    "図書館の男": (1937616896, "AivisSpeech:にせ", "aivis"),
    # 『土地の決まり五話』
    "翔太": (1937616896, "AivisSpeech:にせ", "aivis"),
    "ミサキ": (88, "VOICEVOX:後鬼", "voicevox"),                           # 濡れた足音の列の、七人目
    "店のじいさん": (391794336, "AivisSpeech:ろてじん（長老ボイス）", "aivis"),
    "浩二": (417974880, "AivisSpeech:kokuren", "aivis"),
    "おかみさん": (497929760, "AivisSpeech:morioki", "aivis"),
    "ひだる": (88, "VOICEVOX:後鬼", "voicevox"),                           # 枕もとで
    "牧場主": (258599616, "AivisSpeech:MarkN", "aivis"),
    "くだん": (1431611904, "AivisSpeech:まい", "aivis"),                  # 子どもの顔の子牛
    "船の声": (88, "VOICEVOX:後鬼", "voicevox"),                           # 霧の中・海の上から何人も
    "佐藤": (1937616896, "AivisSpeech:にせ", "aivis"),
    "近所のおばあさん": (497929760, "AivisSpeech:morioki", "aivis"),
    "住職電話": (2029042368, "AivisSpeech:澤原 玄二郎", "aivis"),
    "妹": (1431611904, "AivisSpeech:まい", "aivis"),
    "客の女": (497929760, "AivisSpeech:morioki", "aivis"),
    "喪主": (258599616, "AivisSpeech:MarkN", "aivis"),
    # 『数え様』
    "じいちゃん": (391794336, "AivisSpeech:ろてじん（長老ボイス）", "aivis"),
    "ばあちゃん": (497929760, "AivisSpeech:morioki", "aivis"),
    "健太": (1937616896, "AivisSpeech:にせ", "aivis"),
    "叔父さん": (417974880, "AivisSpeech:kokuren", "aivis"),
    "母さん": (1431611904, "AivisSpeech:まい", "aivis"),
    "母さん電話": (1431611904, "AivisSpeech:まい", "aivis"),
    "数え様": (88, "VOICEVOX:後鬼", "voicevox"),                           # 格子ごし・低く
}
# 話し方の基本。HUMANIZE=True で、文ごと・音ごとに小さなゆらぎを入れて人が読んでいるように近づける
VOICE = dict(speedScale=0.85, intonationScale=1.15, pitchScale=0.0, volumeScale=1.0,
             prePhonemeLength=0.1, postPhonemeLength=0.5, outputSamplingRate=SR)
NARRATOR = "語り"     # 語り手。それ以外の話者は字幕の色を変える
SPEAKER_VOICE = {"剣崎": dict(intonationScale=1.05),
                 # 夜語トバリ：低め・ゆっくり（聞き比べで決めた設定）
                 "トバリ": dict(speedScale=0.78, pitchScale=-0.03, intonationScale=1.1),
                 # 阿井田 茂 Calm：人気の怪談朗読（1分約300字・間は長め・淡々）に合わせた読み方（tools/voicestyle.py で決めた）
                 "語り": dict(speedScale=0.766, intonationScale=1.2, tempoDynamicsScale=1.2, pauseLengthScale=1.7)}
# 音ごとのゆらぎを入れない声（そのままの読みが自然なもの）
PLAIN = {"トバリ"}
HUMANIZE = True
# AivisSpeech の声の基本（intonationScale は「感情の強さ」、tempoDynamicsScale は話す速さの緩急）
AIVIS_VOICE = dict(speedScale=0.80, intonationScale=1.3, tempoDynamicsScale=1.3, postPhonemeLength=0.6)
# 数文をまとめて読ませる（前後の文を見て読むので流れが自然になる）。1回にまとめる上限
GROUP_MAX_LINES, GROUP_MAX_CHARS = 4, 160
# 登場人物（語り以外）の話し方：明るく弾んだ読みにならないよう、感情の強さ・緩急を語りより抑える（オーナー：「明るい感じは雰囲気が壊れる」2026-12-30）
CHAR_VOICE = dict(speedScale=0.82, intonationScale=1.0, tempoDynamicsScale=1.05)
# 登場人物の声を少し暗くする（きらきらした高音を抑え、低めを少し足す）。SPEAKER_FX がある人物はそちらを使う
CHAR_DARK_FX = "equalizer=f=220:t=q:w=1:g=2,equalizer=f=3800:t=q:w=1.5:g=-3,lowpass=f=7500"
# 台本で `剣崎{小声,ゆっくり}> ...` のように書ける話し方の指定
MODS = {
    "ゆっくり": dict(speed=0.88),
    "とてもゆっくり": dict(speed=0.8),
    "はやめ": dict(speed=1.07),
    "小声": dict(volume=0.72, inton=0.75),
    "低く": dict(pitch=-0.035),
    "ため": dict(pause=1.6),
    "平坦": dict(inton=0.6),
}
# 声のエコー：一回だけ跳ね返る音より、短い反射を重ねたほうが部屋で話しているように聞こえる
# 声の高さを下げる（声の質＝フォルマントは保ったまま。1.0=そのまま、0.89≒2半音下げ）
PITCH_SHIFT = {"青山": 0.94, "剣崎": 0.92, "声": 0.88, "父親": 0.95, "戸の声": 0.94, "区長": 0.97,
               "祖母": 0.93, "山の声": 0.8, "叔母": 0.96, "叔母電話": 0.96, "叔父": 0.95, "運転手": 0.95,
               "大女将": 0.92, "主人": 0.95, "棟梁": 0.95, "わらし": 1.04,
               "村上": 0.95, "村上電話": 0.95, "大野": 0.95, "カワリ様": 0.74, "カワリ様電話": 0.74,
               "堰の声": 0.72, "戸の外": 0.74, "大川": 0.97, "大川怯": 0.97,
               "船の声": 0.74, "依頼人の老人": 0.97, "おばあさん": 0.92, "母親電話": 0.97, "母親": 0.97, "タクシーの客": 0.96, "ミサキ": 0.72, "ひだる": 0.70, "くだん": 0.88, "おかみさん": 0.95, "近所のおばあさん": 0.93, "数え様": 0.72, "ばあちゃん": 0.94, "じいちゃん": 0.96}
# 人物ごとの音の加工（遠くの林から・戸ごし・電話ごし）
SPEAKER_FX = {
    "ミサキ": "lowpass=f=1900,aecho=0.8:0.7:90|210:0.4|0.25",
    "ひだる": "lowpass=f=1500,aecho=0.8:0.5:40|90:0.3|0.2",
    "くだん": "highpass=f=200,lowpass=f=3000,aecho=0.8:0.6:60|140:0.35|0.2,vibrato=f=5:d=0.15",
    "船の声": "lowpass=f=1800,aecho=0.8:0.8:120|260|430:0.45|0.3|0.2",
    "数え様": "lowpass=f=2000,aecho=0.8:0.55:50|120:0.35|0.2",
    "住職電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "電話の男": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "母親電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "母さん電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "声": "lowpass=f=2300,aecho=0.8:0.7:110|240|400:0.35|0.25|0.15",
    "戸の声": "highpass=f=160,lowpass=f=1500,aecho=0.8:0.5:35|80:0.3|0.18",
    "役場": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "母電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "叔母電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "番頭電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "女将電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "わらし": "aecho=0.8:0.6:60|130:0.3|0.18",
    "山の声": "lowpass=f=2000,aecho=0.8:0.75:130|280|460:0.4|0.28|0.16",
    "カワリ様": "lowpass=f=2200,aecho=0.8:0.55:45|110:0.35|0.2",
    "カワリ様電話": "highpass=f=300,lowpass=f=2600,acompressor=threshold=-20dB:ratio=4,aecho=0.8:0.5:60:0.3",
    "村上電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "タクミ電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "和代電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "神主電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "沼田の娘電話": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "大川怯": "highpass=f=380,lowpass=f=3200,acompressor=threshold=-20dB:ratio=4",
    "堰の声": "lowpass=f=1400,aecho=0.8:0.8:90|210|380:0.45|0.3|0.18",
    "戸の外": "highpass=f=120,lowpass=f=1300,aecho=0.8:0.5:30|70:0.3|0.18",
}
# マイクで録ったような質感：低音を少し足す→機械っぽい高音を少し抑える→歯擦音を抑える→音量の波をならす
VOICE_CHAIN = ("highpass=f=70,equalizer=f=140:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1.2:g=-2.5,"
               "deesser=i=0.4,acompressor=threshold=-22dB:ratio=3:attack=8:release=150:makeup=2")
VOICE_FX = "aecho=0.8:0.6:19|37|61:0.10|0.07|0.04"   # 部屋の響き（薄く）
BREATH = 0.7          # 文の前に息を吸う音を入れる割合（0で無し）
BREATH_DB = -26       # 息の大きさ（声の平均に対して）
ROOM_TONE_DB = -62    # 無音部分にうっすら残す部屋の空気の音（0なら無し）
BGM_DB = -22         # BGM はナレーションより 22dB 小さく（オーナー：声とかぶらないように。前は -18）
BGM_DUCK_DB = -9     # 声が出ている間は、BGM をさらに 9dB 下げる（話し終わると戻る）
AMB_DB = -28        # 環境音はナレーションより 28dB 小さく
BGM_EQ = "equalizer=f=1800:t=o:w=2:g=-6"   # 声と重なる音域（中高音）を BGM から削る
LINE_GAP = 0.35      # 文と文のあいだに足す間（秒）。ゆっくり語るため
LOUDNESS = -16       # 仕上げの音量（LUFS）。YouTube の基準 -14 より少し控えめ
SE_GAIN = 0.8
FADE_IN, FADE_OUT = 2.0, 1.0


def run(cmd):
    subprocess.run(cmd, check=True)


def read_wav(path):
    with wave.open(str(path)) as w:
        assert w.getframerate() == SR, f"{path}: {w.getframerate()}Hz（{SR}Hz が必要）"
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(axis=1)
    return x


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def load_audio(path):
    """wav 以外（mp3 など）も 48kHz mono に変換して読む"""
    path = Path(path)
    if path.suffix.lower() == ".wav":
        try:
            return read_wav(path)
        except AssertionError:
            pass
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "s16le",
                          "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<i2").astype(np.float32) / 32768


def humanize(query, rng, mods, fine=True):
    """抑揚・間・速さに小さなゆらぎを入れる"""
    m = {"speed": 1.0, "volume": 1.0, "inton": 1.0, "pitch": 0.0, "pause": 1.0}
    for name in mods:
        for k, v in MODS[name].items():
            m[k] = m[k] * v if k != "pitch" else m[k] + v
    query["speedScale"] *= m["speed"] * (rng.uniform(0.97, 1.03) if HUMANIZE else 1)
    query["volumeScale"] *= m["volume"]
    query["intonationScale"] *= m["inton"]
    query["pitchScale"] += m["pitch"]
    if not HUMANIZE or not fine:      # AivisSpeech は声のモデル自体が抑揚を作るので、音ごとの細工はしない
        return query
    query["postPhonemeLength"] = rng.uniform(0.35, 0.75)
    phrases = query["accent_phrases"]
    for i, ap in enumerate(phrases):
        moras = ap["moras"]
        for mo in moras:
            mo["vowel_length"] *= rng.uniform(0.94, 1.08)
            if mo["pitch"] > 0:
                mo["pitch"] += rng.normal(0, 0.03)
        # 読点の間：毎回同じ長さにせず、少し長め＆ばらつかせる
        if ap.get("pause_mora"):
            ap["pause_mora"]["vowel_length"] = rng.uniform(0.22, 0.5) * m["pause"]
        # 間のあとは少し高めに入り直す
        if i > 0 and phrases[i - 1].get("pause_mora"):
            for mo in moras[:2]:
                if mo["pitch"] > 0:
                    mo["pitch"] += 0.06
    # 文の終わりは少し伸ばして、下げて終える
    last = [mo for mo in phrases[-1]["moras"] if mo["pitch"] > 0]
    for k, mo in enumerate(last[-2:]):
        mo["pitch"] -= 0.06 + 0.06 * k
    if phrases[-1]["moras"]:
        phrases[-1]["moras"][-1]["vowel_length"] *= 1.3
    return query


def engine_url(speaker):
    return AIVIS if SPEAKERS[speaker][2] == "aivis" else ENGINE


def tts(text, speaker, cache, mods=()):
    speaker_id = SPEAKERS[speaker][0]
    aivis = SPEAKERS[speaker][2] == "aivis"
    ENGINE_URL = engine_url(speaker)
    char = CHAR_VOICE if (aivis and speaker != NARRATOR) else {}
    voice = {**VOICE, **(AIVIS_VOICE if aivis else {}), **char, **SPEAKER_VOICE.get(speaker, {})}
    shift = PITCH_SHIFT.get(speaker, 1.0)
    fx = SPEAKER_FX.get(speaker, CHAR_DARK_FX if speaker != NARRATOR else "")
    key = hashlib.sha1(json.dumps([text, speaker_id, voice, sorted(mods), HUMANIZE, 2, shift, ENGINE_URL]
                                  + ([fx] if fx else []),
                                  ensure_ascii=False).encode()).hexdigest()[:16]
    path = cache / f"{key}.wav"
    if not path.exists():
        q = urllib.request.Request(f"{ENGINE_URL}/audio_query?" + urllib.parse.urlencode(
            {"text": text, "speaker": speaker_id}), method="POST")
        query = json.load(urllib.request.urlopen(q))
        query.update(voice)
        rng = np.random.default_rng(int(key, 16) % (2**32))
        query = humanize(query, rng, mods, fine=not aivis and speaker not in PLAIN)
        s = urllib.request.Request(f"{ENGINE_URL}/synthesis?speaker={speaker_id}", data=json.dumps(query).encode(),
                                   headers={"Content-Type": "application/json"})
        raw = path.with_suffix(".raw.wav")
        raw.write_bytes(urllib.request.urlopen(s).read())
        if shift != 1.0 or fx:
            af = ",".join(f for f in [f"rubberband=pitch={shift}:formant=preserved:transients=smooth"
                                      if shift != 1.0 else "", fx] if f)
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", af, str(path)])
            raw.unlink()
        else:
            raw.rename(path)
    return load_audio(path)


def fewer_commas(text):
    """文の途中の短いことば（4文字以下：「まだ、」「もう、」「と、」など）のあとの読点を読まない。
    読点ごとに止まると、ぶつ切りで機械っぽく聞こえるため。文頭の「ただ、」などは残す。字幕は台本のまま"""
    parts = text.split("、")
    out = parts[0]
    for i in range(1, len(parts)):
        out += ("" if i - 1 > 0 and len(parts[i - 1]) <= 4 else "、") + parts[i]
    return out


def say_text(text, mods):
    t = spoken(text)
    return t if "ため" in mods else fewer_commas(t)


def tts_group(lines, speaker, cache, mods=()):
    """数文をまとめて読ませ、文の切れ目の無音で1文ずつに切り分けて返す。うまく切れなければ None"""
    texts = [say_text(t, mods) for t in lines]
    whole = tts("".join(texts), speaker, cache, mods)
    hop = SR // 100
    nfr = len(whole) // hop
    db = 20 * np.log10(np.sqrt(np.mean(whole[:nfr * hop].reshape(nfr, hop) ** 2, axis=1)) + 1e-9)
    loud = np.where(db > db.max() - 35)[0]
    s0, s1 = loud[0], loud[-1]
    quiet = db < db.max() - 35
    runs, i = [], s0
    while i < s1:
        if quiet[i]:
            j = i
            while j < s1 and quiet[j]:
                j += 1
            if j - i >= 18:
                runs.append((i, j))
            i = j
        else:
            i += 1
    lens = [len(t) for t in texts]
    cum = np.cumsum(lens) / sum(lens)
    span = s1 - s0
    cuts, prev = [], s0
    for k in range(len(texts) - 1):
        e = s0 + span * cum[k]
        best, bs = None, 0
        for a, b in runs:
            if a <= prev:
                continue
            sc = (b - a) * np.exp(-(((a + b) / 2 - e) / (0.12 * span + 50)) ** 2)
            if sc > bs:
                best, bs = (a, b), sc
        if not best:
            return None
        cuts.append((best[0] + best[1]) // 2)
        prev = best[1]
    edges = [0] + [c * hop for c in cuts] + [len(whole)]
    clips = [whole[edges[k]:edges[k + 1]] for k in range(len(texts))]
    exp_len = [span * hop * l / sum(lens) for l in lens]
    if any(not (0.45 < len(c) / e < 2.2) for c, e in zip(clips, exp_len)):
        return None
    return clips


def plan_groups(events):
    """まとめて読ませる文のかたまりを決める（同じ人・同じ話し方で、間や暗転などをはさまない文）。
    戻り値：最初の文の位置 → そのかたまりの文の位置の一覧"""
    groups, cur = {}, []
    def close():
        if len(cur) > 1:
            groups[cur[0]] = list(cur)
        cur.clear()
    for i, ev in enumerate(events):
        if ev[0] == "say":
            if cur:
                first = events[cur[0]]
                if (ev[1], ev[3]) != (first[1], first[3]) or len(cur) >= GROUP_MAX_LINES or \
                        sum(len(events[j][2]) for j in cur) + len(ev[2]) > GROUP_MAX_CHARS:
                    close()
            if SPEAKERS[ev[1]][2] == "aivis" and "ため" not in ev[3]:
                cur.append(i)
            else:
                close()
        elif ev[0] not in ("image", "title", "tension", "amb"):
            close()
    close()
    return groups


def breath(rng):
    """息を吸う音（0.35〜0.55秒）"""
    n = int(SR * rng.uniform(0.35, 0.55))
    x = np.random.default_rng(int(rng.integers(1 << 30))).standard_normal(n)
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    peak = rng.uniform(1000, 1600)
    f *= np.exp(-((np.log(fr + 1) - np.log(peak)) ** 2) / 0.5) + 0.3 * np.exp(-((fr - 4500) / 1500) ** 2)
    x = np.fft.irfft(f, n)
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * np.clip(t * 1.15, 0, 1)) ** 1.5 * (0.6 + 0.4 * t)
    x = x * env
    return (x / (np.sqrt(np.mean(x ** 2)) + 1e-9)).astype(np.float32)


def parse(script):
    events = []
    for line in script.read_text().splitlines():
        line = line.strip()
        if m := re.match(r"^([^\s{>]+)(?:\{(.*?)\})?>\s*(.+)$", line):
            mods = [x.strip() for x in (m[2] or "").split(",") if x.strip()]
            events.append(("say", m[1], m[3], mods))
        elif m := re.match(r"^\[間\s*([\d.]+)秒?\]$", line):
            events.append(("pause", float(m[1])))
        elif m := re.match(r"^\[暗転\s*([\d.]+)秒?\]$", line):
            events.append(("black", float(m[1])))
        elif m := re.match(r"^\[SE:\s*(.+?)\]$", line):
            events.append(("se", m[1]))
        elif m := re.match(r"^\[画像:\s*(.+?)\]$", line):
            events.append(("image", m[1]))
        elif m := re.match(r"^\[BGM:\s*(on|off)\]$", line):
            events.append(("bgm", m[1]))
        elif m := re.match(r"^\[怖さ:\s*([0-3])\]$", line):      # 重なるBGMの段階（tools/score.py）
            events.append(("tension", int(m[1])))
        elif m := re.match(r"^\[環境:\s*(.+?)\]$", line):         # その場所の環境音（freesound CC0）
            events.append(("amb", m[1]))
        elif m := re.match(r"^\[タイトル:\s*(.+?)\]$", line):
            events.append(("title", m[1]))
        elif m := re.match(r"^\[題字:\s*(.+?)\]$", line):   # 暗転の上に、中央に大きく出す作品名（オープニング用）
            events.append(("bigtitle", m[1]))
        elif m := re.match(r"^\[章:\s*(.+?)\]$", line):     # 話の区切り：題を出し、チャプターに記録
            events.append(("chapter", m[1]))
        elif line.startswith(("[", "{")) or re.search(r"\S>\s", line):
            # 書き方の誤りで黙って抜け落ちないように止める（例：`{ゆっくり}名前>` は誤り。正しくは `名前{ゆっくり}>`）
            sys.exit(f"台本の読めない行: {line}")
    return events


# ---- 字幕 ----
SUB_MAX = 22          # 1枚に出す最大文字数（読点で区切る）
SUB_OTHER_COLOR = "&H00A8D8E8"   # 語り手以外のセリフの色（薄い黄色。ASS は &HAABBGGRR）。語りは白


RUBY = re.compile(r"《(.+?)\|(.+?)》")   # 《字幕の表記|読み方》


def spoken(text):
    return RUBY.sub(lambda m: m[2], text)


def shown(text):
    return RUBY.sub(lambda m: m[1], text)


def split_caption(text):
    """読点・句点で区切り、SUB_MAX 文字までにまとめる"""
    pieces = [p for p in re.split(r"(?<=[、。？！])", text) if p]
    chunks, cur = [], ""
    for p in pieces:
        if cur and (len(cur) + len(p) > SUB_MAX or cur.endswith(("。", "？", "！"))):
            chunks.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        chunks.append(cur)
    return [c.rstrip("、。") or c for c in chunks]


def caption_cues(start, clip_sec, text, speaker):
    """台詞の音声の長さを、文字数に比例して各字幕に割り当てる"""
    head, tail = 0.1, 0.35
    body = max(0.5, clip_sec - head - tail)
    chunks = split_caption(text)
    total = sum(len(c) for c in chunks)
    t, cues = start + head, []
    for c in chunks:
        d = body * len(c) / total
        cues.append((t, t + d + (tail if c is chunks[-1] else 0), c, speaker))
        t += d
    return cues


def ts(sec, sep):
    """SRT（sep=','、ミリ秒）と ASS（sep='.'、1/100秒）の時刻表記"""
    unit = 1000 if sep == "," else 100
    n = int(round(sec * unit))
    whole, frac = divmod(n, unit)
    h, r = divmod(whole, 3600)
    m, s = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{frac:0{3 if sep == ',' else 2}d}"


def write_subtitles(cues, srt_path, ass_path, offset=0.0):
    """offset：冒頭にオープニングを付けるとき、YouTube 用の srt だけその分ずらす（焼き込みの字幕は本編側なのでずらさない）"""
    srt = [f"{i}\n{ts(a + offset, ',')} --> {ts(b + offset, ',')}\n{text}\n" for i, (a, b, text, _) in enumerate(cues, 1)]
    srt_path.write_text("\n".join(srt))
    ass = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, "
        "BorderStyle, Outline, Shadow, MarginL, MarginR, MarginV",
        "Style: Default,IPAGothic,54,&H00F0F0F0,&H00000000,&H80000000,0,2,1,3.5,1.5,80,80,70", "",
        "[Events]", "Format: Layer, Start, End, Style, Text",
    ]
    for a, b, text, sp in cues:
        color = f"{{\\c{SUB_OTHER_COLOR}&}}" if sp != NARRATOR else ""
        ass.append(f"Dialogue: 0,{ts(a, '.')},{ts(b, '.')},Default,{{\\fad(120,120)}}{color}{text}")
    ass_path.write_text("\n".join(ass) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--bgm", default="bgm/gen_eerie.wav")
    ap.add_argument("--old-bgm", action="store_true", help="前の BGM（1曲を流し続ける）で作る")
    ap.add_argument("--audio-only", action="store_true", help="音だけ作って確認する（output/<作品名>/audio_preview.mp3）")
    ap.add_argument("--opening", default="output/_opening/opening.mp4",
                    help="冒頭に付けるチャンネル共通オープニング（tools/opening.py で作る。無ければ付けない）")
    ap.add_argument("--no-opening", action="store_true")
    args = ap.parse_args()
    opening = None if args.no_opening else ROOT / args.opening
    if opening and not opening.exists():
        print(f"オープニング（{args.opening}）が無いので、付けずに作ります")
        opening = None
    op_dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                   str(opening)], capture_output=True, text=True).stdout) if opening else 0.0

    script = (ROOT / args.script).resolve() if not Path(args.script).is_absolute() else Path(args.script)
    name = script.stem
    work = ROOT / "build" / name
    out = ROOT / "output" / name
    cache = work / "tts"
    for d in (work, out, cache):
        d.mkdir(parents=True, exist_ok=True)

    used = {ev[1] for ev in parse(script) if ev[0] == "say"}
    unknown = used - SPEAKERS.keys()
    if unknown:
        sys.exit(f"台本に知らない話者がいます: {', '.join(sorted(unknown))}（tools/build.py の SPEAKERS に追加してください）")
    for url in sorted({engine_url(k) for k in used}):
        try:
            urllib.request.urlopen(f"{url}/version", timeout=3)
        except Exception:
            sys.exit(f"音声エンジン（{url}）につながりません。音声は作らずに止めます。")

    # ---- タイムラインを組む ----
    t = 0.0
    voice_clips, se_clips, bgm_marks, segments, titles, cues, chapters, bigtitles = [], [], [], [], [], [], [], []
    used_speakers = set()
    tension_marks, amb_marks = [], []
    events = parse(script)
    pre, n_group, n_fallback = {}, 0, 0
    for first, idx in plan_groups(events).items():
        clips = tts_group([events[j][2] for j in idx], events[first][1], cache, events[first][3])
        if clips:
            pre.update(zip(idx, clips))
            n_group += 1
        else:
            n_fallback += 1
    print(f"まとめ読み {n_group} か所（切り分けに失敗して1文ずつにしたところ {n_fallback}）")
    for ei, ev in enumerate(events):
        kind = ev[0]
        if kind == "say":
            used_speakers.add(SPEAKERS[ev[1]][1])
            clip = pre[ei] if ei in pre else tts(say_text(ev[2], ev[3]), ev[1], cache, ev[3])
            voice_clips.append((t, clip))
            cues += caption_cues(t, len(clip) / SR, shown(ev[2]), ev[1])
            t += len(clip) / SR + LINE_GAP
        elif kind == "pause":
            t += ev[1]
        elif kind == "black":
            segments.append((t, None))
            bgm_marks.append((t, "off"))
            t += ev[1]
        elif kind == "se":
            se_clips.append((t, load_audio(ROOT / ev[1])))
        elif kind == "image":
            segments.append((t, ROOT / ev[1]))
        elif kind == "bgm":
            bgm_marks.append((t, ev[1]))
        elif kind == "tension":
            tension_marks.append((t, ev[1]))
        elif kind == "amb":
            amb_marks.append((t, None if ev[1] == "off" else ev[1]))
        elif kind == "title":
            titles.append((t, ev[1]))
        elif kind == "bigtitle":
            bigtitles.append((t, ev[1]))
        elif kind == "chapter":
            titles.append((t, ev[1]))
            chapters.append((t, ev[1]))
    total = t + 0.5
    if chapters:     # YouTube のチャプター（概要欄に貼る）。最初は 0:00 から始める決まり
        def mmss(x):
            x = int(x)
            return f"{x // 60}:{x % 60:02d}" if x < 3600 else f"{x // 3600}:{x % 3600 // 60:02d}:{x % 60:02d}"
        marks = [(a + op_dur, name) for a, name in chapters]
        if marks[0][0] < 10:     # 最初の話がすぐ始まるときは、その話を 0:00 にする（YouTube は各チャプター10秒以上が必要）
            marks[0] = (0, marks[0][1])
        else:
            marks.insert(0, (0, "はじめに"))
        lines = [f"{mmss(a)} {name}" for a, name in marks]
        (out / "chapters.txt").write_text("\n".join(lines) + "\n")
    print(f"長さ {total:.1f} 秒 / 台詞 {len(voice_clips)} / SE {len(se_clips)} / 画像 {len(segments)}")

    # ---- 音声 ----
    n = int(SR * total) + SR
    voice = np.zeros(n, np.float32)
    for st, c in voice_clips:
        i = int(st * SR)
        voice[i:i + len(c)] += c
    speech = np.abs(voice) > 0.01
    v_rms = np.sqrt(np.mean(voice[speech] ** 2)) if speech.any() else 0.1
    brng = np.random.default_rng(42)
    for st, c in voice_clips:
        if BREATH and brng.random() < BREATH:
            b = breath(brng) * v_rms * 10 ** (BREATH_DB / 20)
            i = int((st + 0.06) * SR) - len(b)        # 話し始めの直前で吸い終わる
            if i > 0 and not speech[i:i + len(b)].any():
                voice[i:i + len(b)] += b
    if ROOM_TONE_DB:
        room = np.random.default_rng(7).standard_normal(n).astype(np.float32)
        room = np.cumsum(room) * 0.02; room -= np.convolve(room, np.ones(4801) / 4801, "same")   # こもった低いノイズ
        room = room / (np.sqrt(np.mean(room ** 2)) + 1e-9) * 10 ** (ROOM_TONE_DB / 20)
        voice += room
    voice_raw = work / "voice_raw.wav"
    voice_fx = work / "voice_fx.wav"
    write_wav(voice_raw, voice / (np.max(np.abs(voice)) + 1e-9) * 0.7)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice_raw), "-af", f"{VOICE_CHAIN},{VOICE_FX}",
         "-ar", str(SR), "-ac", "1", str(voice_fx)])
    voice = read_wav(voice_fx)[:n]
    voice = np.pad(voice, (0, n - len(voice)))

    se = np.zeros(n, np.float32)
    for st, c in se_clips:
        i = int(st * SR)
        c = c[: n - i]
        se[i:i + len(c)] += c * SE_GAIN

    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ROOT / args.bgm), "-af", BGM_EQ,
         "-ar", str(SR), "-ac", "1", str(bgm_eq := work / "bgm_eq.wav")])
    bgm_src = load_audio(bgm_eq)
    if args.old_bgm:
        reps = int(np.ceil(n / len(bgm_src)))
        bgm = np.tile(bgm_src, reps)[:n]
    else:      # 怖さに合わせて重なっていく BGM（tools/score.py）
        offs = [st for st, state in bgm_marks if state == "off"]
        bgm = score.build_score(n, tension_marks, offs, bgm_src)
        k = 0.7 / (np.max(np.abs(bgm)) + 1e-9)
        raw_rms = np.sqrt(np.mean(bgm ** 2)) * k
        write_wav(work / "bgm_layers_raw.wav", bgm * k)
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / "bgm_layers_raw.wav"), "-af", BGM_EQ,
             "-ar", str(SR), "-ac", "1", str(work / "bgm_layers.wav")])
        bgm = load_audio(work / "bgm_layers.wav")[:n]
        bgm = np.pad(bgm, (0, n - len(bgm)))
        # 音量の基準は「怖さ1」の重なり（ここが -22dB）。怖さ2・3はそこから大きくなる
        bgm_ref = k * score.ref_rms() * np.sqrt(np.mean(bgm ** 2)) / (raw_rms + 1e-9)
    gain = np.zeros(n, np.float32)
    level, last = 0.0, 0
    for st, state in sorted(bgm_marks) + [(total + 1, "end")]:
        i = min(int(st * SR), n)
        gain[last:i] = level if not isinstance(level, tuple) else 0
        if state == "end":
            break
        target = 1.0 if state == "on" else 0.0
        if target != level:
            f = int((FADE_IN if target else FADE_OUT) * SR)
            j = min(i + f, n)
            gain[i:j] = np.linspace(level, target, j - i)
            last = j
        else:
            last = i
        level = target
    speech = np.abs(voice) > 0.01
    voice_rms = np.sqrt(np.mean(voice[speech] ** 2)) if speech.any() else 0.1
    bgm_rms = (np.sqrt(np.mean(bgm ** 2)) if args.old_bgm else bgm_ref) + 1e-9
    bgm_gain = voice_rms / bgm_rms * 10 ** (BGM_DB / 20)
    # 声が出ている間は BGM を下げる（すぐ下げて、ゆっくり戻す）
    win = int(0.05 * SR)
    env = np.convolve(np.abs(voice), np.ones(win) / win, mode="same") > 0.004
    duck = np.where(env, 10 ** (BGM_DUCK_DB / 20), 1.0).astype(np.float32)
    rel = 1 - np.exp(-1 / (0.6 * SR))      # 戻るときは 0.6 秒かけて
    att = 1 - np.exp(-1 / (0.08 * SR))     # 下げるときは 0.08 秒で
    sm = np.empty_like(duck); cur = 1.0
    for k in range(0, n, 256):             # 256 サンプルごとに追いかける（速さのため）
        target = duck[k]
        a = att if target < cur else rel
        cur += (target - cur) * (1 - (1 - a) ** 256)
        sm[k:k + 256] = cur
    mix = voice + se + bgm * gain * bgm_gain * sm
    if amb_marks:   # 環境音は BGM が消えても残す（無音の瞬間にも、その場所の空気だけ聞こえる）
        amb = score.build_ambience(n, [(a, ROOT / p if p else None) for a, p in amb_marks], load_audio)
        amb_gain = voice_rms / (np.sqrt(np.mean(amb[amb != 0] ** 2)) + 1e-9) * 10 ** (AMB_DB / 20)
        mix += amb * amb_gain * (0.5 + 0.5 * sm)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    mix_wav = work / "mix.wav"
    write_wav(mix_raw := work / "mix_raw.wav", mix[: int(SR * total)])
    # 全体の音量をそろえる（2回に分けて測ってから、同じ割合で上げ下げする＝静かな間はそのまま静か）
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mix_raw), "-af",
                           f"loudnorm=I={LOUDNESS}:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mix_raw), "-af",
         f"loudnorm=I={LOUDNESS}:TP=-1.5:LRA=20:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
         f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}",
         "-ar", str(SR), "-ac", "1", str(mix_wav)])
    if args.audio_only:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mix_wav), "-b:a", "160k", str(out / "audio_preview.mp3")])
        print("音だけ:", (out / "audio_preview.mp3").relative_to(ROOT))
        return

    # ---- 映像（画像ごとにゆっくりズーム → まとめて色・ざらつき・四すみ） ----
    seg_files = []
    bounds = segments + [(total, "end")]
    for k, ((st, img), (en, _)) in enumerate(zip(bounds, bounds[1:])):
        dur = en - st
        frames = max(1, round(dur * FPS))
        f = work / f"seg{k:02d}.mp4"
        if img is None:
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                 f"color=black:s={W}x{H}:r={FPS}", "-frames:v", str(frames),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(f)])
        else:
            fade = min(0.8, dur / 4)
            vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                  f"zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d=1:s={W}x{H}:fps={FPS},"
                  f"fade=t=in:st=0:d={fade:.2f},fade=t=out:st={dur - fade:.2f}:d={fade:.2f}")
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(img),
                 "-vf", vf, "-frames:v", str(frames),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(f)])
        seg_files.append(f)
    lst = work / "segments.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in seg_files))

    # 見た目（オーナー決定：D「にじみ・暗め」）：明るいところを大きくぼかして重ね、全体も少しぼかす→暗め・彩度低め
    # → ざらつき → 四すみを暗く。写真のリアルさを少し消して、古いフィルムのようににじませる
    look = ("split[lk0][lk1];[lk1]gblur=sigma=12[lk2];[lk0][lk2]blend=all_mode=lighten:all_opacity=0.6,gblur=sigma=1.2,"
            "eq=brightness=-0.15:saturation=0.3:contrast=1.05,noise=alls=12:allf=t,vignette=PI/4")
    for st, text in titles:
        a = f"if(lt(t,{st}+1),(t-{st}),if(lt(t,{st}+4),1,({st}+5-t)))"
        look += (f",drawtext=fontfile={FONT}:text='{text}':fontsize=46:fontcolor=0xDDDDDD"
                 f":x=(w-text_w)/2:y=h-260:enable='between(t,{st},{st}+5)':alpha='{a}'")
    for st, text in bigtitles:
        a = f"if(lt(t,{st}+1.2),(t-{st})/1.2,if(lt(t,{st}+3.5),1,max(0,({st}+4.5-t))))"
        look += (f",drawtext=fontfile={ROOT / 'fonts/ShipporiMinchoB1-ExtraBold.ttf'}:text='{text}':fontsize=88:fontcolor=0xD8D8D8"
                 f":x=(w-text_w)/2:y=(h-text_h)/2:enable='between(t,{st},{st}+4.5)':alpha='{a}'")
    srt_path, ass_path = out / "subtitles.srt", work / "subtitles.ass"
    write_subtitles(cues, srt_path, ass_path, op_dur)
    look += f",ass={ass_path}"     # 字幕はざらつきの後に重ねて、くっきり読めるようにする
    video = out / "video.mp4"
    if opening:     # チャンネル共通のオープニング → 本編 の順につなぐ
        graph = (f"[0:v]{look}[mv];[2:v]fps={FPS},format=yuv420p,setsar=1[ov];"
                 f"[2:a]aresample={SR},aformat=channel_layouts=mono[oa];[1:a]aformat=channel_layouts=mono[ma];"
                 "[ov][oa][mv][ma]concat=n=2:v=1:a=1[v][a]")
        filt = ["-i", str(opening), "-filter_complex", graph, "-map", "[v]", "-map", "[a]"]
    else:
        filt = ["-vf", look, "-map", "0:v", "-map", "1:a"]
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-i", str(mix_wav), *filt,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(video)])

    (work / "speakers.json").write_text(json.dumps(sorted(used_speakers), ensure_ascii=False))
    print("完成:", video.relative_to(ROOT))
    print("使った話者:", ", ".join(sorted(used_speakers)))


if __name__ == "__main__":
    main()
