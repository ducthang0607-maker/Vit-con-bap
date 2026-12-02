# 🐥 Vịt Con Bắp – xưởng làm video thiếu nhi

Toàn bộ code để làm video cho kênh **Vịt Con Bắp** (YouTube / TikTok, bé 2–5 tuổi).
Video và nhạc (`.mp4`, `.mp3`, `.wav`) **không** lưu ở đây — chỉ lưu code, lời bài hát, kịch bản.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `engine/` | Bộ dựng video bằng Python (vẽ nhân vật, giọng đọc, nhạc, xuất video) |
| `engine/art.py` | Vẽ Bắp, con vật, xe, hình khối, trái cây, đạo cụ (tất cả vẽ bằng code, không dùng hình của ai) |
| `engine/bap.py` | Lõi: dòng thời gian, giọng đọc (edge-tts), hiệu ứng âm thanh, nhạc nền, xuất video song song |
| `engine/videos.py` | 5 video học: màu sắc, xe cộ, con vật, đếm số, hình khối (bản dài + Shorts) |
| `engine/songs.py` | 10 bài hát: lời, phối khí theo thể loại, giọng hát tổng hợp, karaoke, cảnh theo lời |
| `engine/sing.py` | Tổng hợp giọng hát từ giọng đọc (pyworld) |
| `engine/thumbs.py` | Thumbnail 1280×720 |
| `engine/suno_asr.py`, `engine/suno_align.py` | Nhận bài hát từ **Suno** → dò thời điểm từng chữ (Whisper) → dữ liệu karaoke cho Remotion |
| `engine/qa_songs.py`, `engine/asr.py` | Kiểm tra lời hát bằng Whisper |
| `remotion/` | Bộ hoạt hình kiểu mới (React + Remotion): Bắp vẽ vector, cảnh nền động, karaoke |
| `docs/HUONG-DAN-DANG-VIDEO.md` | Tiêu đề, mô tả, tags, lịch đăng |
| `docs/PHAN-TICH-KENH-THIEU-NHI.md` | Phân tích các kênh thiếu nhi lớn trên YouTube + đề xuất cho Bắp |

## Cài đặt

```bash
pip install -r engine/requirements.txt
cd remotion && npm install
```
Cần thêm `ffmpeg`. Font Baloo 2 (giấy phép OFL) đã có trong `engine/assets/`.

## Dùng nhanh

```bash
cd engine
python3 videos.py colors            # video học dài  (colors | vehicles | animals | counting | shapes | vnfruits)
python3 videos.py colors_short      # bản Shorts dọc
python3 videos.py colors --stills 5,20   # chỉ xuất ảnh thử
python3 songs.py vit-con-bap        # bài hát (giọng tổng hợp), thêm --v cho bản dọc
python3 thumbs.py                   # tất cả thumbnail
```
Kết quả nằm trong `engine/out/`.

### Làm video từ bài hát Suno (cách cho chất lượng tốt nhất)
1. Tạo bài trên Suno (**gói trả phí** nếu muốn kiếm tiền) với lời + mô tả phong cách.
2. Dò lời và tạo dữ liệu karaoke:
   ```bash
   cd engine
   python3 suno_asr.py /duong/dan/bai.mp3          # tạo <8 ký tự đầu tên file>_words.json
   python3 suno_align.py bai.mp3 xxxxxxxx_words.json ../remotion/src/song.json ../remotion/public/mix.wav
   ```
   (Lời và cảnh từng câu khai báo ở đầu `suno_align.py` – sửa cho bài mới.)
3. Xuất video:
   ```bash
   cd remotion
   npx remotion render src/index.ts Song  out/bai.mp4      # ngang 1920×1080
   npx remotion render src/index.ts SongV out/bai-doc.mp4  # dọc 1080×1920
   ```

## Giọng thoại tiểu phẩm (`engine/skits.py`)
Dùng **VieNeu-TTS v3 Turbo** (github.com/pnnbao97/VieNeu-TTS) – giọng tiếng Việt tự nhiên, chạy được trên CPU.
Giấy phép Apache-2.0; trang mô hình ghi rõ âm thanh tạo ra được dùng cho nội dung thương mại / kiếm tiền.
Mỗi nhân vật = 1 giọng có sẵn + chỉnh cao độ (bảng `VIENEU` trong `skits.py`). Đặt `SKIT_VOICE=edge` để quay về giọng cũ.
Lưu ý: thư viện ONNX mới báo lỗi "External data path escapes model directory" với bộ nhớ đệm Hugging Face → chép file thật đè lên liên kết tắt trong `~/.cache/huggingface/hub/models--*/snapshots`.

```bash
cd engine && python3 skits.py          # dựng âm thanh + dòng thời gian 3 tiểu phẩm
cd ../remotion && npx remotion render src/index.ts Skit-heo-con-tham-an out/heo.mp4
```

## Lưu ý bản quyền
- Hình vẽ, nhạc đệm, giai điệu, lời: tự làm. "Dung dăng dung dẻ" là đồng dao dân gian.
- Bài hát Suno: chỉ kiếm tiền được nếu tạo **trong lúc dùng gói trả phí**. Điều khoản Suno **cấm** dùng bài Suno để huấn luyện mô hình AI.
- Remotion miễn phí cho cá nhân / công ty ≤ 3 người.
- YouTube: luôn chọn "Nội dung dành cho trẻ em". TikTok: bật nhãn nội dung AI.
