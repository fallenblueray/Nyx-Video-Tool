import os
import subprocess
import argparse

def run_cmd(cmd):
    print(f"執行指令: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"錯誤:\n{result.stderr}")
    return result.returncode == 0

def extract_tail_frame(video_path, output_image):
    """擷取影片的最後一幀"""
    print(f"正在從 {video_path} 擷取尾幀...")
    # 使用 -sseof 抓取最後 0.1 秒的畫面
    cmd = [
        "ffmpeg", "-y", "-sseof", "-0.1", "-i", video_path,
        "-update", "1", "-q:v", "2", output_image
    ]
    if run_cmd(cmd):
        print(f"✅ 尾幀已儲存至: {output_image}")

def build_short(v1, v2, text, audio, output_file):
    """拼接影片、加上字幕與音效"""
    print("開始合成 12 秒短片...")
    
    # 1. 建立拼接清單
    concat_list = "concat_list.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        f.write(f"file '{v1}'\n")
        f.write(f"file '{v2}'\n")
    
    merged_video = "temp_merged.mp4"
    
    # 2. 拼接影片
    cmd_concat = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", 
        "-i", concat_list, "-c", "copy", merged_video
    ]
    if not run_cmd(cmd_concat):
        return

    # 3. 加入字幕與音效
    cmd_final = ["ffmpeg", "-y", "-i", merged_video]
    
    if audio:
        cmd_final.extend(["-i", audio])
    
    # 字幕濾鏡設定 (置中、底部、白字黑邊)
    # 注意：這裡假設系統有內建字體，若無可替換 fontfile 路徑
    vf_filter = ""
    if text:
        # 處理單引號跳脫
        safe_text = text.replace("'", "\u2019")
        vf_filter = f"drawtext=text='{safe_text}':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=h-(h/5):borderw=3:bordercolor=black"
    
    if vf_filter:
        cmd_final.extend(["-vf", vf_filter])
        
    cmd_final.extend(["-c:v", "libx264", "-preset", "fast", "-crf", "22"])
    
    if audio:
        cmd_final.extend(["-c:a", "aac", "-b:a", "192k", "-shortest"])
    
    cmd_final.append(output_file)
    
    if run_cmd(cmd_final):
        print(f"✅ 最終短片已成功匯出至: {output_file}")
    
    # 清理暫存檔
    if os.path.exists(concat_list): os.remove(concat_list)
    if os.path.exists(merged_video): os.remove(merged_video)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NyxAI 短片自動化合成工具")
    parser.add_argument("--v1", required=True, help="第一段 6 秒影片 (Grok 生成)")
    parser.add_argument("--v2", help="第二段 6 秒影片 (尾幀延伸生成)")
    parser.add_argument("--text", help="要壓在影片上的提示詞字幕 (例如: '> 輸入指令：讓她失去理智')")
    parser.add_argument("--audio", help="背景音樂或配音檔案 (.mp3 / .wav)")
    parser.add_argument("--out", default="nyx_final_short.mp4", help="輸出的最終影片檔名")
    parser.add_argument("--extract-only", action="store_true", help="只執行擷取尾幀，不合成影片")

    args = parser.parse_args()

    # 步驟 1: 永遠先擷取第一段影片的尾幀
    tail_image = args.v1.rsplit('.', 1)[0] + "_tail.jpg"
    extract_tail_frame(args.v1, tail_image)

    # 步驟 2: 如果有提供第二段影片，則進行合成
    if not args.extract_only and args.v2:
        build_short(args.v1, args.v2, args.text, args.audio, args.out)