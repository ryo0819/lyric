import argparse
import os
import sys

import certifi

# 証明書の検証は無効にせず、certifi の証明書リストを使う
os.environ.setdefault("SSL_CERT_FILE", certifi.where())


def format_lrc_timestamp(seconds: float) -> str:
    """
    秒数を LRC 形式のタイムスタンプ（mm:ss.xx）にする。

    先に 1/100 秒単位へ丸めてから分と秒に分けるので、
    59.996 秒が「00:60.00」になるような繰り上がりの誤りが起きない。
    """
    centiseconds = max(0, round(seconds * 100))
    minutes, centiseconds = divmod(centiseconds, 60 * 100)
    secs, centiseconds = divmod(centiseconds, 100)
    return f"{minutes:02}:{secs:02}.{centiseconds:02}"


def segments_to_lrc_lines(segments) -> list:
    """Whisper の segments を LRC の行のリストにする。"""
    return [
        f"[{format_lrc_timestamp(segment['start'])}]{segment['text']}"
        for segment in segments
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="音声ファイルを文字起こしして LRC ファイルを作ります。")
    parser.add_argument("audio", help="文字起こし対象の音声ファイル")
    parser.add_argument("-o", "--output", default="output.lrc", help="出力する LRC ファイル（既定: output.lrc）")
    parser.add_argument("-m", "--model", default="medium", help="Whisper のモデル名（既定: medium）")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.audio):
        print(f"音声ファイルが見つかりません: {args.audio}", file=sys.stderr)
        return 1

    # whisper の読み込みは重いので、引数の確認が終わってから行う
    import whisper

    # モデルのロード
    model = whisper.load_model(args.model)

    # 文字起こし
    result = model.transcribe(args.audio)

    # LRC 形式で書き出す
    with open(args.output, "w", encoding="utf-8") as f:
        for line in segments_to_lrc_lines(result["segments"]):
            f.write(line + "\n")
    return 0


# 使い方: python onsei.py <音声ファイル> [-o output.lrc] [-m medium]
if __name__ == "__main__":
    sys.exit(main())
