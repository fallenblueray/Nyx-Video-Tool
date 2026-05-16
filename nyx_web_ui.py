import gradio as gr
import os
import subprocess
from nyx_shorts_maker import extract_tail_frame, build_short

def process_extract(v1_file):
    if not v1_file:
        return None, "請先上傳第一段影片"
    
    v1_path = v1_file.name
    output_image = v1_path.rsplit('.', 1)[0] + "_tail.jpg"
    
    try:
        extract_tail_frame(v1_path, output_image)
        if os.path.exists(output_image):
            return output_image, "✅ 尾幀擷取成功！請長按圖片儲存，並丟給 Grok 生成下一段影片。"
        else:
            return None, "❌ 擷取失敗，請檢查影片格式。"
    except Exception as e:
        return None, f"❌ 發生錯誤: {str(e)}"

def process_merge(v1_file, v2_file, text_prompt, audio_file):
    if not v1_file or not v2_file:
        return None, "請確保已上傳第一段與第二段影片"
    
    v1_path = v1_file.name
    v2_path = v2_file.name
    audio_path = audio_file.name if audio_file else None
    
    output_video = "nyx_final_short_web.mp4"
    
    try:
        build_short(v1_path, v2_path, text_prompt, audio_path, output_video)
        if os.path.exists(output_video):
            return output_video, "✅ 影片合成成功！請點擊下載。"
        else:
            return None, "❌ 合成失敗，請檢查輸入檔案。"
    except Exception as e:
        return None, f"❌ 發生錯誤: {str(e)}"

# 建立 Gradio 介面
with gr.Blocks(title="NyxAI 短片自動化流水線", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🌸 NyxAI 短片自動化流水線")
    gr.Markdown("手機友善版：上傳影片、擷取尾幀、一鍵合成 12 秒短片。")
    
    with gr.Tab("步驟 1: 擷取尾幀"):
        gr.Markdown("上傳 Grok 生成的前 6 秒影片，系統會自動抓取最後一幀圖片。")
        with gr.Row():
            v1_input_extract = gr.File(label="上傳前 6 秒影片 (v1)", file_types=["video"])
        extract_btn = gr.Button("📸 擷取尾幀", variant="primary")
        with gr.Row():
            tail_image_output = gr.Image(label="擷取結果 (長按儲存)")
            extract_status = gr.Textbox(label="狀態", interactive=False)
            
        extract_btn.click(
            fn=process_extract,
            inputs=[v1_input_extract],
            outputs=[tail_image_output, extract_status]
        )
        
    with gr.Tab("步驟 2: 合成最終短片"):
        gr.Markdown("將前 6 秒、後 6 秒影片拼接，並壓上字幕與配音。")
        with gr.Row():
            v1_input_merge = gr.File(label="上傳前 6 秒影片 (v1)", file_types=["video"])
            v2_input_merge = gr.File(label="上傳後 6 秒影片 (v2)", file_types=["video"])
        
        text_input = gr.Textbox(label="影片字幕 (例如: > 輸入指令：讓她失去理智)", placeholder="輸入要壓在影片上的文字...")
        audio_input = gr.File(label="上傳配音/音樂 (可選)", file_types=["audio"])
        
        merge_btn = gr.Button("🎬 一鍵合成 12 秒短片", variant="primary")
        
        with gr.Row():
            final_video_output = gr.Video(label="最終短片預覽")
            merge_status = gr.Textbox(label="狀態", interactive=False)
            
        merge_btn.click(
            fn=process_merge,
            inputs=[v1_input_merge, v2_input_merge, text_input, audio_input],
            outputs=[final_video_output, merge_status]
        )

if __name__ == "__main__":
    # 啟動伺服器，允許外部連線
    demo.launch(server_name="0.0.0.0", server_port=8000, share=True)