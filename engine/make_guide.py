"""Append the music-video section + posting calendar to the upload guide."""
import os, subprocess
import songs
OUT = songs.OUT

META = {
    "vit-con-bap": ("Vịt Con Bắp 🐥 Bài Hát Chủ Đề | Nhạc Thiếu Nhi Vui Nhộn", "Bài hát chủ đề của kênh! Bé cùng vịt con Bắp lạch bạch đi chơi, chào các bạn, đếm sao và hát quạc quạc quạc!", "vịt con, bài hát vịt con, nhạc thiếu nhi, bài hát cho bé, nhạc cho bé vui nhộn"),
    "dung-dang-dung-de": ("Dung Dăng Dung Dẻ 🎶 Đồng Dao Cho Bé | Vịt Con Bắp", "Bài đồng dao quen thuộc của tuổi thơ Việt Nam, cùng Bắp và các bạn mèo, heo, chó dắt tay nhau đi chơi!", "dung dăng dung dẻ, đồng dao, đồng dao cho bé, đồng dao việt nam, nhạc thiếu nhi"),
    "be-danh-rang": ("Bé Đánh Răng 🪥 Bài Hát Thói Quen Tốt Cho Bé | Vịt Con Bắp", "Xoạt xoạt xoạt! Bài hát giúp bé thích đánh răng buổi sáng và buổi tối. Bố mẹ bật bài này khi bé đánh răng nhé!", "bé đánh răng, bài hát đánh răng, thói quen tốt cho bé, dạy bé đánh răng, nhạc thiếu nhi"),
    "rua-tay": ("Rửa Tay Sạch Sẽ 🧼 Bài Hát Cho Bé | Wash Your Hands | Vịt Con Bắp", "Xoa xoa xoa, chà chà chà! Vi trùng ơi chạy đi thôi! Bài hát giúp bé rửa tay đúng cách trước khi ăn.", "rửa tay, bài hát rửa tay, dạy bé rửa tay, thói quen tốt, nhạc thiếu nhi"),
    "nong-trai-vui-ve": ("Nông Trại Vui Vẻ 🐮🐷🐔 Bài Hát Con Vật | Vịt Con Bắp", "Meo meo, gâu gâu, ụm bò, ụt ịt, ò ó o, be be, ộp ộp! Bé hát cùng các bạn con vật ở nông trại nhé!", "nông trại vui vẻ, bài hát con vật, tiếng kêu con vật, nhạc thiếu nhi, con vật cho bé"),
    "xe-cuu-hoa": ("Xe Cứu Hỏa O E O E 🚒 Bài Hát Xe Cho Bé | Vịt Con Bắp", "Xe cứu hỏa màu đỏ tươi tới giải cứu mèo con mắc kẹt trên cây! Có cả xe cảnh sát, xe buýt và tàu hỏa.", "xe cứu hỏa, bài hát xe cứu hỏa, xe cho bé, o e o e, nhạc thiếu nhi"),
    "cau-vong-oi": ("Cầu Vồng Ơi 🌈 Bài Hát Màu Sắc Cho Bé | Vịt Con Bắp", "Mưa rơi tí tách, nắng lên rồi, cầu vồng bảy màu xuất hiện! Bé cùng Bắp hát và học màu sắc nhé.", "cầu vồng, bài hát cầu vồng, màu sắc cho bé, nhạc thiếu nhi, bé học màu"),
    "dem-sao": ("Đếm Sao ⭐ Bài Hát Đếm Số Cho Bé | Vịt Con Bắp", "Một ông sao, hai ông sao… Bé cùng Bắp đếm sao trên bầu trời đêm. Bài hát nhẹ nhàng, phù hợp trước giờ đi ngủ.", "đếm sao, bài hát đếm số, bé học đếm, nhạc thiếu nhi, nhạc ru bé ngủ"),
    "an-trai-cay": ("Ăn Trái Cây 🍎🍌 Bài Hát Ăn Ngoan Cho Bé | Vịt Con Bắp", "Măm măm măm! Bài hát giúp bé thích ăn trái cây: táo, chuối, cam, nho, dưa hấu. Ăn ngoan chóng lớn!", "ăn trái cây, bài hát ăn ngoan, bé ăn ngoan, trái cây cho bé, nhạc thiếu nhi"),
    "ngu-ngon-nhe": ("Ngủ Ngon Nhé 🌙 Nhạc Ru Bé Ngủ | Lullaby | Vịt Con Bắp", "Bài hát ru nhẹ nhàng với tiếng hộp nhạc, giúp bé thư giãn trước giờ đi ngủ. À ơi à…", "nhạc ru bé ngủ, hát ru, lullaby, nhạc cho bé ngủ ngon, nhạc thiếu nhi"),
}

GN = {"pop": "pop ukulele", "march": "hành khúc", "disco": "disco", "reggae": "reggae", "country": "đồng quê banjo", "rock": "rock",
      "sweet": "nhẹ nhàng", "latin": "Latin", "lull": "hát ru hộp nhạc"}
VN = {"female": "nữ", "male": "nam", "duet": "song ca nam–nữ"}

def dur(p):
    try:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
        return f"{int(d // 60)}:{int(d % 60):02d}"
    except Exception: return "?"

def lyrics_text(sid):
    out, last = [], None
    for kind, p in songs.S[sid]["parts"]:
        if not isinstance(p, list): continue
        block = [ln["text"].replace("^", "") for ln in p]
        txt = ("[Điệp khúc]\n" if kind == "chorus" else "") + "\n".join(block)
        if (kind == "chorus" and last == "chorus") or (out and txt == out[-1]): continue
        out.append(txt); last = kind
    return "\n\n".join(out)

def section():
    s = ["## B. VIDEO CA NHẠC (10 bài, bản làm lại: mỗi bài một thể loại nhạc)\n",
         "Lời và giai điệu do kênh tự sáng tác; riêng **Dung dăng dung dẻ** là đồng dao dân gian. Giọng hát là **giọng máy tổng hợp** (xem lưu ý ở cuối).\n"]
    for i, sid in enumerate(songs.ORDER, 1):
        base = f"song-{i:02d}-{sid}"; title, desc, tags = META[sid]
        g, bpm_, vc = songs.GENRE[sid]
        s.append(f"### Bài {i:02d} – {songs.S[sid]['title']}  ·  {GN[g]}, giọng {VN[vc]}")
        s.append(f"- File: `{base}.mp4` ({dur(os.path.join(OUT, base + '.mp4'))}), bản dọc `{base}-doc.mp4`")
        s.append(f"- Thumbnail: `thumbs/{base}.jpg`")
        s.append(f"- **Tiêu đề:** {title}")
        s.append("- **Mô tả:**\n```\n" + desc + "\n\n🎵 Lời bài hát:\n" + lyrics_text(sid) +
                 "\n\n👶 Phù hợp bé 1–5 tuổi. " + ("Lời: đồng dao dân gian Việt Nam. Giai điệu & phối khí: Vịt Con Bắp." if sid == "dung-dang-dung-de" else "Nhạc và lời: Vịt Con Bắp.") + "\n#VitConBap #NhacThieuNhi #BaiHatChoBe\n```")
        s.append(f"- **Tags:** {tags}\n")
    return "\n".join(s)

CAL = """
---

## B2. VIDEO TỔNG HỢP (dài, giúp tăng thời gian xem)

- `tong-hop-1-be-hoc-cung-bap.mp4` (12:17): 5 video học nối liền.
  **Tiêu đề:** Bé Học Cùng Bắp – Tổng Hợp 12 Phút 🍎🚒🐱 | Màu Sắc, Xe, Con Vật, Đếm Số, Hình Khối
- `tong-hop-2-be-hat-cung-bap.mp4` (16:05): 10 bài hát nối liền.
  **Tiêu đề:** Tuyển Tập Nhạc Thiếu Nhi Vịt Con Bắp – 16 Phút 🎶 | Bé Đánh Răng, Rửa Tay, Nông Trại Vui Vẻ…
- Thumbnail tổng hợp: dùng lại `01-mau-sac_A.jpg` và `song-01-vit-con-bap.jpg`, hoặc nhờ mình làm riêng.
- Mô tả: liệt kê các phần kèm mốc thời gian (chapters), ví dụ `0:00 Màu sắc`, `2:23 Xe cộ`... (mình có thể tạo sẵn nếu bạn cần).

---

## C. LỊCH ĐĂNG GỢI Ý (7 tuần, ~3 video dài + 4 Shorts/tuần)

Giờ đăng tốt: **17h–19h** các ngày thường, **8h–10h** cuối tuần. Đăng đều quan trọng hơn đăng nhiều.

| Tuần | Thứ 2 (YouTube dài) | Thứ 4 (YouTube dài) | Thứ 6 (YouTube dài) | Shorts/TikTok (mỗi 1–2 ngày) |
|---|---|---|---|---|
| 1 | 01 Màu sắc | Bài 01 Vịt Con Bắp | 02 Xe gì đây | 01-short, song-01-doc, 02-short |
| 2 | Bài 03 Bé đánh răng | 03 Con gì kêu thế | Bài 02 Dung dăng dung dẻ | song-03-doc, 03-short, song-02-doc |
| 3 | 04 Đếm số | Bài 05 Nông trại vui vẻ | Bài 06 Xe cứu hỏa | 04-short, song-05-doc, song-06-doc |
| 4 | 05 Hình khối | Bài 04 Rửa tay | Bài 07 Cầu vồng ơi | 05-short, song-04-doc, song-07-doc |
| 5 | Bài 09 Ăn trái cây | Bài 08 Đếm sao | Bài 10 Ngủ ngon nhé | song-09-doc, song-08-doc, song-10-doc |
| 6 | **TỔNG HỢP 1** (video học) | – | **TỔNG HỢP 2** (ca nhạc) | Đăng lại Shorts nào nhiều view nhất |
| 7 | Xem số liệu → làm thêm video giống video tốt nhất | | | |

**TikTok:** dùng bản dọc (`-short` / `-doc`). Viết chú thích cho **bố mẹ**, ví dụ:
*"Bé nhà mình nghe bài này là tự đi đánh răng luôn 😆 Bản đầy đủ trên YouTube Vịt Con Bắp nha bố mẹ 💛 #mevabe #nuoidaycon #nhacthieunhi"*

---

## D. LƯU Ý QUAN TRỌNG

1. **Giọng đọc và giọng hát là giọng máy.** Mình đã dùng Whisper để "nghe" lại và kiểm tra: lời đọc ở video học rõ ràng. Lời hát nghe được phần lớn, nhưng một số từ có vần lướt hoặc âm cuối kém rõ ("meo", "chơi", "xinh", "Bắp"). Video luôn có chữ karaoke chạy theo nên bé và bố mẹ vẫn theo được. **Nếu kênh có tiến triển, nên thu giọng hát thật** (bạn hoặc thuê ca sĩ) để chất lượng tốt hơn hẳn. Mình có thể xuất **bản nhạc nền không lời (beat)** của từng bài để thu đè giọng.
2. Luôn chọn **"Nội dung dành cho trẻ em"** trên YouTube.
3. Trên TikTok, bật **nhãn nội dung AI** vì dùng giọng máy.
4. **Không mua view/sub**, không đặt tiêu đề câu view sai nội dung.
5. Sau 48h mỗi video, xem **CTR** (tỷ lệ bấm, nên trên 5%) và **thời lượng xem trung bình**. Video nào tốt thì làm thêm video cùng chủ đề.
"""

if __name__ == "__main__":
    p = os.path.join(OUT, "HUONG-DAN-DANG-VIDEO.md")
    txt = open(p).read()
    marker = "## B. VIDEO CA NHẠC"
    txt = txt[: txt.index(marker)] if marker in txt else txt
    open(p, "w").write(txt + section() + CAL)
    print("ok")
