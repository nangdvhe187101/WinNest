# Kiểm chứng Q12 — wine-run-exe

- Ngày: 2026-12-04
- Feature: `wine-run-exe` (CONTEXT v0.1.0 APPROVED, Q12 phải xong trước `/sdd-spec`)
- Trạng thái: **đã kết thúc kiểm chứng** (Human dừng sau bước B, 15:37). F1, bước 6, bước 7 **chưa kiểm**.
- Người thực hiện: Agent (Claude Code) chạy lệnh; Human (nang) quan sát màn hình. Human đồng ý tải 2 file và chạy bước 2–9 trước khi thực hiện.
- Máy: macOS 26.3, arm64. Wine Gcenx 11.21 (bản đã kiểm ở `verify-embed-wine-2026-12-04.md`).
- Nơi làm việc: `/private/tmp/claude-501/s/111709352472/scratchpad/q12/` (ngoài repository). Prefix mới: `q12/prefix`. `WINEDLLOVERRIDES=winemenubuilder.exe=d`. Không đụng `~/.wine`.

## 0. Tóm tắt

| Mục | Kết quả | Xử lý ở đâu (đề xuất) |
| :--- | :--- | :--- |
| Ứng dụng Windows chạy được (Notepad, Notepad++ 64-bit), gõ tiếng Việt | **Đạt** | `wine-run-exe` SPEC |
| Phím Cmd+A/C/V/X/Z/Shift+Z/F/S, Cmd+W (với bốn giá trị `Mac Driver` trong prefix) | **Đạt** (Notepad++) | Đặt cấu hình prefix: A3/A4 (môi trường ứng dụng); `wine-run-exe` ghi phụ thuộc |
| `Quit Wine` hỏi lưu, Cancel giữ dữ liệu, chỉ đóng một ứng dụng | **Đạt** (chỉ Notepad đi kèm Wine) | Cơ sở cho yêu cầu Cmd+Q |
| Ẩn tên và logo Wine: Dock, Cmd+Tab, tên menu `Wine`, `Hide Wine`, `Quit Wine` | **Chưa đạt** | Đóng gói app (feature riêng, ngoài A1–A8); `wine-run-exe` SPEC ghi yêu cầu Q13b và phụ thuộc |
| Ứng dụng Windows giữ icon gốc trên Dock | **Đạt** (Notepad++); tên vẫn là "wine" | Đóng gói app |
| Cmd+Q thoát như ứng dụng Mac | **Chưa đạt** (Cmd+Q thành Ctrl+Q); cách (1) gán ⌘Q cho `Quit Wine` **chưa kiểm** | PLAN của feature nhận yêu cầu phím tắt |
| Hiển thị (menu xuống dòng, ba ô vuông, font khó nhìn) | **Chưa đạt**; F1, F2, F3 **chưa kiểm** | A6 |
| Đóng cửa sổ nhưng tiến trình còn chạy, hộp hỏi lưu bị che | **Chưa đạt** (Notepad++ và Notepad) | A7/A8 |
| Chương trình Windows mở và ghi được file thật trong thư mục cá nhân | **Rủi ro xác nhận** | A3/A4; quyết định lại rủi ro Q1 của `embed-wine` trước phát hành |
| Lần chạy đầu trên prefix mới 138,4 giây; prefix có sẵn 13,6 giây | Đo một lần | `wine-run-exe` SPEC (trạng thái "đang chuẩn bị"); `embed-wine` T016 |
| `exit=1` (Q7) | Quan sát: tiến trình bị `wineserver -k` cho exit 1; đóng bình thường cho exit 0 | `embed-wine` T016 |
| Hộp thoại khi tạo prefix lần đầu | Không nhớ rõ; ảnh lúc 14:04 không có | Chưa kết luận |
| Hộp thoại sập (bước 6, 7), About, Option + phím, `File > Open` tên ổ đĩa | **Chưa kiểm** | PLAN `wine-run-exe` (hộp thoại sập thuộc Q13b) |

Phạm vi: một máy, mỗi số đo một lần, một ứng dụng 64-bit, chạy trực tiếp binary `wine` (chưa bọc app bundle, chưa chạy từ WinNest).

## 1. Tải và giải nén (bước 1, 2)

| File | Dung lượng | Kết quả |
| :--- | :--- | :--- |
| `npp.8.9.9.1.portable.x64.zip` (release `v8.9.9.1`, repo `notepad-plus-plus/notepad-plus-plus`) | 8.369.720 byte | SHA-256 `cbcefa34677e10fe6dd19802f7d6b3b9860cd6de62afeaae7680e09c51b47779`, khớp file checksums và digest GitHub |
| `npp.8.9.9.1.checksums.sha256` | 1.271 byte | Dùng để đối chiếu. Chữ ký `.sig` không kiểm |

Giải nén vào thư mục rỗng `q12/npp`: 27 MiB, không có đường dẫn tuyệt đối hay `..`.

## 2. Bước 3 — `wine notepad` trên prefix mới

### 2.1 Đo từ máy

| Mục | Kết quả |
| :--- | :--- |
| Bắt đầu | 14:01:12 |
| Tiến trình `notepad.exe` xuất hiện | Sau 138,4 giây (đo một lần) |
| Lệnh kết thúc | Sau 227,8 giây (khoảng 14:05:00), exit code 0 |
| Tiến trình Wine lúc 14:05:10 và 14:07:24 | Không còn |
| Tên tiến trình khi Notepad chạy | `start.exe`, `wineserver`, `services.exe`, `explorer.exe`, `winedevice.exe`, `svchost.exe`, `plugplay.exe`, `notepad.exe` |
| Prefix | 333 MiB; `dosdevices/z:` → `/` |
| Log | Không có dòng nhắc `mono` hay `gecko` |

### 2.2 Human quan sát

| Mục | Quan sát |
| :--- | :--- |
| Cửa sổ | "Untitled - Notepad" đã hiện (ảnh chụp lúc 14:04, không bấm giờ chính xác; Agent không nhận được ảnh) |
| O2 Dock | Có một icon mới, rê chuột hiện **"wine"**, hình cuốn sổ có bút chì và ly rượu vang |
| O4 Thanh menu | Cạnh logo Apple ghi **"Wine"**, bên cạnh có mục "Window" |
| Phím tắt (chưa đổi cấu hình) | **Cmd+A và Cmd+C không hoạt động** |
| O1 hộp thoại trước khi Notepad hiện | Không nhớ rõ; ảnh chụp lúc 14:04 không có hộp thoại |
| O10 macOS hỏi quyền hoặc đòi Rosetta | Không nhớ rõ |
| Menu chi tiết, About, Cmd+Tab | **Chưa quan sát** |
| Cách Notepad bị đóng | Cửa sổ đã đóng; Human không nhớ chắc đã đóng bằng cách nào. Máy: exit code 0 khoảng 14:05:00 |

### 2.3 Kết luận tạm

- Khi dùng bình thường, tên "wine" **hiện ra** ở Dock và thanh menu; icon Dock có hình ly rượu vang. Đây là chạy trực tiếp binary `wine`, chưa bọc app bundle.
- Lần chạy đầu trên prefix mới lâu hơn nhiều so với 8–10 giây đã đo trên prefix có sẵn.

## 2A. Bước 4 — `wine notepad` trên prefix đã có

| Mục | Kết quả | Nguồn |
| :--- | :--- | :--- |
| Tiến trình `notepad.exe` xuất hiện | Sau 13,6 giây (từ 14:10:44) | Máy |
| Kết thúc | Khoảng 14:15:44, exit code 0, không còn tiến trình Wine | Máy |
| Cách đóng | Không nhớ | Human |
| Cửa sổ Notepad | Có hiện | Human |
| Hộp thoại trước khi hiện | Không thấy | Human |
| macOS hỏi quyền | Không thấy | Human |
| Dock | Vẫn là logo Wine (icon Notepad có ly rượu vang); lúc 14:04 rê chuột thấy "wine" | Human |
| Thanh menu | Có chữ "Wine" | Human |
| Menu "Wine" | `Hide Wine`, `Hide Others` (⌥⌘H), `Show All`, `Quit Wine` (**⌥⌘Q**) | Ảnh Human chụp khoảng 14:25, Agent đã xem |
| Menu "Window" | `Minimize` (⌘M), `Zoom`, các mục sắp xếp cửa sổ của macOS, `Chuyển sang Toàn Màn hình` (⌃⌥⌘F), `Bring All to Front`, `Untitled - Notepad`. Không thấy chữ "Wine" trong menu này | Ảnh Human chụp khoảng 14:25, Agent đã xem |
| `Help > About`; Cmd+Tab | **Chưa xem** | Human |

Ảnh được chụp trên phiên Notepad Human mở lúc khoảng 14:16, tức trước khi đặt cấu hình phím (khoảng 14:24). Kết luận từ ảnh: tên "Wine" nằm ở tên menu ứng dụng, `Hide Wine` và `Quit Wine`; phím tắt thoát mà menu ghi là ⌥⌘Q, không phải ⌘Q.

Human tự chạy thêm Notepad bằng Terminal lúc khoảng 14:17: cửa sổ hiện, thanh menu ghi "Wine", Dock vẫn là icon đó. Máy xác nhận tiến trình này dùng prefix `q12/prefix` (thư mục server khớp inode), `~/.wine` không tồn tại.

Q7: hai lần Notepad kết thúc đều có exit code 0, nhưng cách đóng không được ghi, nên **chưa giải thích được** `exit=1` trước đó.

### Notepad Human tự chạy trong Terminal (khoảng 14:16 đến trước 14:52)

Human đóng bằng **nút đỏ**, sau đó chạy `echo "exit=$?"` và nhận **`exit=0`** (Human báo). Lúc 14:52:55 máy không còn tiến trình Wine nào, nên không cần `wineserver -k`. Bốn giá trị phím vẫn còn trong `user.reg`.

Q7: đóng bằng nút đỏ cho exit 0. Lần `exit=1` trước đó (ở `embed-wine`) vẫn **chưa rõ nguyên nhân**.

## 3. Yêu cầu sản phẩm mới (Human, 2026-12-04)

Trong ứng dụng Windows chạy qua WinNest, người dùng dùng phím tắt kiểu Mac (Cmd+C, V, X, A, Z, S, F, Q, W) mà không phải tự cấu hình.

**Yêu cầu bổ sung (Human, khoảng 15:06):** Cmd+Q phải thoát ứng dụng Windows như ứng dụng Mac, và vẫn hỏi lưu nếu có thay đổi chưa lưu. Kết quả hiện tại: **chưa đạt** (mục 5.3).

Chưa đưa vào SPEC hay artifact đã duyệt. Đề xuất feature và lệnh cập nhật sẽ ghi sau khi thử xong.

## 4. Thử cấu hình phím (Human đồng ý ngày 2026-12-04)

Đặt trong prefix tạm, khóa `HKCU\Software\Wine\Mac Driver`: `LeftCommandIsCtrl`, `RightCommandIsCtrl`, `LeftOptionIsAlt`, `RightOptionIsAlt` bằng `y`.

Bằng chứng tĩnh: `winemac.so` chứa chuỗi `LeftOptionIsAlt`, `RightOptionIsAlt`; với hai tên `*CommandIsCtrl` chỉ tìm thấy mảnh chuỗi `CommandIsCtr…`. Hiệu quả của cả bốn giá trị **chưa kiểm chứng**.

Đã đặt lúc khoảng 14:24: trước khi đặt, khóa chưa tồn tại; sau khi đặt, `reg query` trả đủ bốn giá trị `REG_SZ` `y`. Lúc 14:52:55 không còn tiến trình Wine; Notepad++ được mở mới lúc 14:53:04.

## 5. Bước 5 — Notepad++ 8.9.9.1 với bốn giá trị phím

### 5.1 Máy

Tiến trình `notepad++.exe` được tạo ngay, nhưng lúc 14:54:26 `wineboot` của phiên mới vừa xong hoặc mới xong không lâu; không đo được thời điểm cửa sổ hiện.

### 5.2 Cửa sổ và giao diện (Human quan sát; Agent xem một ảnh chụp lúc 15:00)

| Mục | Kết quả |
| :--- | :--- |
| Cửa sổ | Có hiện; tiêu đề ban đầu `new 1 - Notepad++ [Administrator]` |
| Hộp thoại | Ảnh Human chụp lúc 14:56 và 14:58 không thấy hộp thoại; ngoài các thời điểm đó chưa kiểm chứng |
| Dock | Một icon mới là icon Notepad++, không có ly rượu vang. Rê chuột hiện tên **"wine"** (Human báo) |
| Thanh menu macOS | Cạnh logo Apple ghi **"Wine"**, bên cạnh có "Window" |
| Menu "Wine" khi chạy Notepad++ | `Hide Wine`, `Hide Others` (⌥⌘H), `Show All` (mờ), `Quit Wine` (⌥⌘Q), không đổi sau khi đặt bốn giá trị phím (Human báo) |
| Cmd+Tab | Hiện tên **"wine"** (Human báo) |
| `About Notepad++` | Human bỏ qua, **chưa kiểm chứng** |
| Tên ổ đĩa trong `File > Open` | **Chưa kiểm chứng** (Human không ghi nhận) |
| Menu trong cửa sổ Notepad++ | Bị xuống nhiều dòng, có 3 ô vuông cạnh dấu `?`. **Nguyên nhân chưa rõ** |

Suy luận, chưa kiểm chứng: Dock dùng icon của chính file `.exe`; hình ly rượu vang thấy ở bước 3–4 có thể là icon của Notepad đi kèm Wine.

### 5.3 Phím tắt

| Phím | Kết quả |
| :--- | :--- |
| Cmd+A, Cmd+C, Cmd+V, Cmd+X, Cmd+Z, Cmd+Shift+Z, Cmd+F, Cmd+S | Hoạt động (Human báo) |
| Gõ tiếng Việt | Gõ được (Human báo); tên bộ gõ không ghi |
| Cmd+W | Đóng tab (Human báo) |
| Cmd+Q | **Không thoát ứng dụng**; chú thích (comment) dòng đang đứng (Human báo). Suy luận: Notepad++ nhận Ctrl+Q |
| ⌥⌘Q (phím của `Quit Wine`) | **Chưa kiểm chứng** |
| Option + phím | Human bỏ qua, **chưa kiểm chứng** |

So với trước khi đặt cấu hình (Cmd+A, Cmd+C không hoạt động trong Notepad), kết quả phù hợp với việc bốn giá trị có tác dụng. Chưa tách được giá trị nào cần thiết; phép so sánh cũng đổi ứng dụng (Notepad sang Notepad++).

### 5.4 Bằng chứng đọc máy lúc 15:07 (không chạy thêm, không đổi gì)

- `lsappinfo`: tiến trình Notepad++ tên `"wine"`, `bundleID=NULL`, đường dẫn `lib/wine/x86_64-unix/wine`, loại `Foreground`.
- `lib/wine/x86_64-unix/wine` có `__info_plist` nhúng: `CFBundleIdentifier=org.winehq.wine`, `CFBundleName=Wine` (`bin/wine` thì không có). Suy luận: đây là nguồn của tên trên menu.
- `winemac.so` có chuỗi `applicationShouldTerminate:` và `macdrv_app_quit_requested`. Hành vi khi thoát **chưa kiểm chứng**.
- Máy chưa có preference domain hay file nào chứa chữ `wine` trong `~/Library/Preferences`; `NSGlobalDomain` không có phím tắt tùy chỉnh liên quan.

## 6. Rủi ro truy cập file

- Chương trình Windows chạy qua Wine **đã mở được một file thật trong thư mục Documents** của người dùng, đường dẫn dạng `C:\users\<tên người dùng>\Documents\...`, và hiển thị nội dung có tô màu cú pháp (Human báo; Agent thấy trên ảnh). Đây là bằng chứng trực tiếp cho rủi ro đã ghi ở `embed-wine` PLAN Q1 (liên kết mặc định tới thư mục cá nhân).
- Bản Notepad++ portable lưu cấu hình trong thư mục giải nén tạm, nên thư mục này có thể chứa đường dẫn hoặc bản sao lưu liên quan tới file đã mở. Agent không đọc các file đó.
- File có bị thay đổi trong lúc thử hay không: **chưa kiểm chứng**. Lần thử Cmd+Q đã chú thích một dòng; Agent không biết dòng đó thuộc tab nào.

### 6.1 Đóng Notepad++ và dấu vết file thật (khoảng 15:05–15:18)

- Human bấm nút đỏ đóng cửa sổ Notepad++; cửa sổ biến mất nhưng tiến trình `notepad++.exe` **vẫn chạy** (15:09:34, 15:09:50 còn `Foreground`, khoảng 14% CPU; 15:13 và 15:17:51 vẫn còn). Sau đó Human thấy **hộp hỏi lưu** (bị che hoặc không hiện ngay trước đó) và **chọn CÓ lưu** (Human đính chính lúc khoảng 15:20; báo trước đó ghi nhầm là không lưu). Tiến trình vẫn còn lúc 15:17:51. Nguyên nhân **chưa rõ**.
- 15:18:02 Agent chạy `wineserver -k` chỉ trên prefix `q12` (Human cho phép; thư mục server khớp inode prefix `q12`). 15:18:07 không còn tiến trình Wine. Lệnh khởi chạy ghi exit 0 sau 1500,9 giây.
- Feature cần xử lý: hành vi đóng ứng dụng, hộp thoại bị che và tiến trình còn sót thuộc **A7/A8 (dừng và log)**; việc hộp thoại hiện đúng phía trước có thể liên quan **A6 (đồ họa)**. Chưa kiểm chứng nguyên nhân.
- Notepad++ portable lưu phiên trong thư mục tạm `q12/npp`: `session.xml` (và bản `.bak`) còn **một tab trỏ tới file thật** trong thư mục cá nhân, có một tham chiếu bản sao lưu; thư mục `backup/` hiện **rỗng**. Nếu mở lại Notepad++ này, nó có thể khôi phục tab đó. Theo đồng ý của Human, Agent xóa đúng hai file `session.xml` và `session.xml.inCaseOfCorruption.bak`; không xóa gì khác.
- Agent chỉ đọc metadata (không đọc nội dung) của file thật: **thời điểm sửa đổi 15:16:52**, kích thước 75.441 byte. Ảnh chụp lúc 15:00 cho thấy Notepad++ báo độ dài 75.442. Thời điểm sửa trùng khoảng Human chọn lưu, nên rất có thể Notepad++ đã ghi file thật. Nội dung thay đổi **chưa kiểm chứng**; Human tự kiểm tra bằng git, Agent không đọc, không sửa file đó.

## 6A. Vấn đề hiển thị — **chưa đạt** (Human, khoảng 15:12)

So với Notepad++ trên Windows: menu bị xuống nhiều dòng; ba nút `+ ▼ ✕` ở góc phải menu thành ba ô vuông; font chữ khác và khó nhìn hơn.

Bằng chứng đọc từ prefix tạm và runtime (không đổi gì):

- Font Wine đi kèm (`share/wine/fonts`): `tahoma`, `tahomabd`, `marlett`, `symbol`, `webdings`, `wingding` (TrueType) và các font bitmap `.fon`. Không có Segoe UI, Courier New, Consolas, Arial. `drive_c/windows/Fonts` của prefix rỗng.
- `FontSubstitutes`: `MS Shell Dlg` và `MS Shell Dlg 2` → `Tahoma`; `Helvetica` → `Arial`; các mục Courier New, Times New Roman chỉ đổi theo bảng mã.
- `HKCU\Software\Wine\Fonts` có `LogPixels=0x60` (96 DPI). `FontSmoothing=2`, `FontSmoothingType=1`.
- `winemac.so` có chuỗi `RetinaMode` (tùy chọn hiển thị độ phân giải đầy đủ); `win32u.so` có xử lý `SystemLink` (font dự phòng).

Nguyên nhân có thể (**đều chưa kiểm chứng**): thiếu font mà Notepad++ dùng, nên Wine thay bằng font khác; font dự phòng không có ký tự của ba nút, nên hiện ô vuông; font thay thế rộng hơn hoặc cách Wine dàn menu khác Windows, làm menu xuống dòng; hiển thị 96 DPI trên màn hình Retina rồi được phóng to, làm chữ mờ.

Quyết định Human (15:18): F2, F3 (thêm font Liberation, Noto, DejaVu) **chưa tải, chuyển sang A6**. F1 (RetinaMode, LogPixels) được thử trong prefix tạm sau bước A.

## 6B. Bước A — `Quit Wine` với hai Notepad (15:20–15:26)

Hai lệnh `wine notepad` riêng trên prefix `q12`, cùng một `wineserver`; chỉ gõ chữ thử, không lưu, không mở file.

| Mục | Kết quả | Nguồn |
| :--- | :--- | :--- |
| Hai cửa sổ hiện, gõ được | Có | Human |
| Bấm `Wine > Quit Wine` (bằng chuột) | Hiện hộp hỏi lưu | Human |
| Chọn không lưu | Đóng **một** cửa sổ; cửa sổ kia vẫn còn | Human |
| Chọn Cancel | Không cửa sổ nào bị đóng | Human |
| Notepad thứ nhất (PID 92991) | Kết thúc khoảng 15:25:36, exit 0 | Máy |
| Notepad thứ hai (PID 93043) | Vẫn chạy lúc 15:25:46 | Máy |

Kết luận tạm: `Quit Wine` **có hỏi lưu**, Cancel giữ được dữ liệu, và chỉ đóng một tiến trình Windows chứ không đóng mọi ứng dụng trong prefix. Suy luận (chưa kiểm chứng): mỗi tiến trình Windows có GUI là một ứng dụng macOS riêng (`lsappinfo` liệt kê riêng từng tiến trình `"wine"`), nên `Quit Wine` chỉ tác động ứng dụng đang ở trước. Human thử lại trên cửa sổ còn lại: `Quit Wine` rồi Cancel thì cửa sổ và chữ vẫn còn; `Quit Wine` rồi No thì cửa sổ đóng.

Sau khi cửa sổ thứ hai đóng, tiến trình `notepad.exe` (PID 93043) **vẫn chạy** lúc 15:32:10 và 15:32:26 (0% CPU, macOS vẫn coi là `Foreground`), giống hiện tượng của Notepad++ ở mục 6.1. Nguyên nhân chưa rõ.

15:35:01 Agent chạy `wineserver -k` chỉ trên prefix `q12` (Human cho phép; Human xác nhận icon Notepad còn trên Dock nhưng bấm vào không thấy cửa sổ hay hộp thoại). 15:35:05 không còn tiến trình Wine. Lệnh khởi chạy Notepad thứ hai ghi **exit 1** sau 859,5 giây. Q7: một nguồn có thể của `exit=1` là tiến trình bị dừng bởi `wineserver -k` (một lần quan sát, chưa kiểm chứng là nguồn duy nhất).

**Phạm vi:** kết quả bước A mới kiểm với Notepad đi kèm Wine, **chưa kiểm với Notepad++**.

## 6C. Bước B — gán ⌘Q cho `Quit Wine` (15:35–15:37)

- Trước khi ghi: domain `org.winehq.wine` và `wine` không tồn tại, không có file plist; `NSGlobalDomain` không có `NSUserKeyEquivalents`. Bản lưu ở `q12/run/B-prefs/`.
- 15:35:17 ghi `org.winehq.wine NSUserKeyEquivalents = { "Quit Wine" = "@q"; }`; Notepad mở lúc 15:35:31.
- Human **không báo quan sát** của bước này, nên hiệu quả của cách (1) **chưa kiểm**.
- 15:37:10 Notepad vẫn chạy; Agent chạy `wineserver -k` trên prefix `q12` (Human cho phép trước). 15:37:15 không còn tiến trình Wine; Notepad ghi exit 1.
- Hoàn lại (Human không giữ): `defaults delete org.winehq.wine NSUserKeyEquivalents`, sau đó xóa file `~/Library/Preferences/org.winehq.wine.plist` rỗng (`{}`) mà bước này tạo ra. Kiểm lại: domain không tồn tại, file không tồn tại, `NSGlobalDomain` không đổi.

## 6D. Chưa kiểm theo quyết định Human

F1 (`RetinaMode`, `LogPixels`), bước 6 (tạo lỗi sập) và bước 7 (tắt hộp thoại sập bằng registry): **chưa kiểm**.

## 7. Cách đáp ứng yêu cầu Cmd+Q (phân tích, chưa cách nào được kiểm chứng)

| Cách | Quyền macOS | Rủi ro mất dữ liệu | Hạn chế chính |
| :--- | :--- | :--- | :--- |
| (1) Đổi phím của `Quit Wine` bằng `NSUserKeyEquivalents` | Dự kiến không cần | Phụ thuộc việc `Quit Wine` có hỏi lưu không | Chưa biết Cmd+Q tới menu trước hay tới ứng dụng Windows; khớp theo đúng tên mục menu; có thể áp cho mọi Wine cùng identifier |
| (2a) WinNest bắt Cmd+Q bằng event tap | Accessibility (có thể thêm Input Monitoring) | Phụ thuộc cách WinNest yêu cầu thoát; không được force terminate | Mất tác dụng khi thoát WinNest, trong khi Q9a cho ứng dụng chạy tiếp |
| (2b) WinNest đăng ký hot key chỉ khi tiến trình Wine ở trước | Dự kiến không cần | Như (2a) | Như (2a) |
| (3) Sửa và build Wine | Không | Phụ thuộc bản sửa | Trái phạm vi đã duyệt của `wine-run-exe`; ảnh hưởng `embed-wine` (bản Gcenx ghim); nghĩa vụ LGPL và bảo trì |

## AI Agent Recommendation

- Status: PENDING HUMAN REVIEW
- Scope: kiểm chứng Q12, phím tắt, Cmd+Q và hiển thị cho `wine-run-exe`; đã kết thúc
- Recommendation: Chấp nhận báo cáo làm đầu vào cho `/sdd-spec --feature=wine-run-exe`. SPEC ghi yêu cầu ẩn tên Wine (Q13b) với kết quả chưa đạt và phụ thuộc feature đóng gói app; ghi thời gian chuẩn bị lần đầu đã đo. Hai yêu cầu mới (phím tắt kiểu Mac, Cmd+Q) chưa có trong CONTEXT đã duyệt: Human quyết định đưa vào `wine-run-exe` bằng `/sdd-update --artifact=context` trước SPEC, hay giao cho A3/A4.
- Evidence: log, kết quả và danh sách tiến trình trong `q12/run/`; quan sát của Human ở 2.2 và 2A; quét chuỗi tĩnh `winemac.so`; kết quả Notepad++ ở mục 5.
- Risks and assumptions: Chương trình Windows mở được file thật của người dùng (mục 6). Hiển thị chưa đạt (mục 6A). Một máy, mỗi số đo một lần. Thư mục tạm có thể mất khi khởi động lại.
- Alternatives considered: Kiểm thêm F1, bước 6, 7 và cách (1) trước SPEC; không làm theo quyết định Human, để lại cho PLAN và A6.
- Required human decision: Duyệt báo cáo; quyết định nơi nhận yêu cầu phím tắt và Cmd+Q.

## Human Final Review

- Status: APPROVED
- Decision: Chap nhan bao cao kiem chung Q12, gom cac muc dat, chua dat va chua kiem
- Reviewer: nang
- Reviewed at: 2026-12-04T15:39:48+07:00
- Follow-up: Phim tat kieu Mac va Cmd+Q thoat ung dung giao cho A3/A4, Cmd+Q chua chung minh lam duoc. An ten Wine tren Dock, Cmd+Tab, menu can feature dong goi app, nhom chua phan cong. Hien thi giao cho A6. Tien trinh con chay sau khi dong cua so giao cho A7/A8. Muc chua kiem xu ly o PLAN va A6. Viet SPEC wine-run-exe, khong sua CONTEXT.
