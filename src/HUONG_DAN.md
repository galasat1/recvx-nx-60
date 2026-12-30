# Code Veronica (recvx, v1.1-nx) + LSFG x2 (21/12/2026)

- Nguồn: `gerisson1996/RESIDENT-CODE-VERONICA-NX-PORT` 513b2aa, cây build WSL `~/cv_lsfg/src`.
- Dựng: `goi.sh` (lấy glad, SDL2_image, libpng, libwebp vào `~/cv_lsfg/pf`, không cài hệ thống; libpng `.zst` giải bằng bsdtar) -> `va_lsfg_cv.py` -> `build_cv_wsl.sh`.
- Không đặt `-DCMAKE_C_FLAGS` (đè mất cờ toolchain, lỗi `cannot find -lnx`); dùng env CFLAGS/LDFLAGS.
- Đẩy: `python ..\day_lsfg_port.py cv day <nro>`; trả gốc: `... cv tra`. TID 05201BF6C41D3000.
- Đo: `do_menu.py` (menu), `do_cv.py` (vào phòng giam đầu game), `cv.py env on|off`.
- `lsfg_cv.c`: khung sinh -> khung thật -> chờ khung mới; lưu/trả texture, sampler, UBO, program quanh `lsw_gl_run`. Log `/switch/recvx/recvx-lsfg.log`.
- `cv_core.c` (tách luồng game sang nhân 1): KHÔNG dùng.
- **Bản port của Vân = v1.1-nx + bảng độ rộng chữ Việt 103 byte (`FontSz`, message.c; offset 0xaac900 trong NRO).** `va_lsfg_cv.py` đã chép bảng này; thiếu thì phụ đề giãn chữ, tràn màn hình. Build lại port nào có bản Việt cũng phải so NRO trên thẻ với bản phát hành (`so_goc.py`).

## Số đo cuối (21/12 18:33-18:46, cấu hình gốc của Vân, 960p, không OC)
- Menu, phim, túi đồ: 30/60. Phòng giam lúc điều khiển: 27-28 thật / 54-56 hiển thị. Cảnh lửa qua song sắt: 24/48.
- Chưa đo khu ngoài trời, cảnh đông quái.
- `RECVX_GPU_TIME=1` làm chậm game: có nó menu chỉ 25/50, bỏ ra 30/60. Đừng dùng để đo fps; đọc `recvx-lsfg.log`.

## Lỗi sẵn của bản gốc
- Chưa có save nào mà bấm LOAD GAME -> khoảng 1 fps và đứng (65.536 tam giác mỗi khung).
- FTP trả 450 (không phải 550) khi file không tồn tại -> kiểm bằng LIST.
