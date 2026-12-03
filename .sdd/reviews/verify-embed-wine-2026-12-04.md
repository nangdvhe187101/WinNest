# Kiểm chứng V1, V4, V5 và phân loại thư viện — embed-wine

- Ngày: 2026-12-04
- Feature: `embed-wine` (SPEC v1.0.0 APPROVED & LOCKED)
- Gate liên quan: RFC-001 §5 (V1, V4 trước PLAN), SPEC mục 8 (V5, phân loại thư viện trước PLAN)
- Người thực hiện: Agent (Claude Code), mọi bước tải và giải nén đều có Human đồng ý trước
- Máy: macOS 26.3 (25D125), arm64, Xcode 26.4.1
- Nơi làm việc: thư mục tạm ngoài repository, `/private/tmp/claude-501/s/111709352472/scratchpad/wine-verify/`. Không có file Wine nào được đưa vào repository.
- Mục 1 đến 8 là phân tích tĩnh: `tar -t`, `file`, `otool -l`, `otool -L`, `lipo`, `codesign -dv`, `strings`, `du`. Sau đó Human cho phép chạy 3 lệnh Wine; kết quả ở mục 9.

## 1. Tóm tắt

| ID | Kết quả | Mức chắc chắn |
| :--- | :--- | :--- |
| V1 | Chỉ có một binary `wine`, không có `wine64`. `wine` và `wineserver` là Mach-O 64-bit x86_64. `bin/wine --version` in `wine-11.21` | Đã kiểm chứng (tĩnh và chạy) |
| V4 | Gốc runtime là `Wine Devel.app/Contents/Resources/wine/`, gồm `bin/`, `lib/`, `share/` | Đã kiểm chứng |
| macOS tối thiểu | `wine`, `wineserver`: minos 10.15. Info.plist: `LSMinimumSystemVersion` 10.15. **Ngoại lệ: `lib/libvulkan.1.4.350.dylib` có minos 26.0** | Đã đọc từ binary. Ảnh hưởng của ngoại lệ chưa kiểm chứng |
| Dung lượng | File tải 225.612.636 byte; khối tar 1.036.746.240 byte; thực tế trên đĩa 893 MiB | Đã đo |
| V5 | Có hỗ trợ tải tiếp: `Accept-Ranges: bytes`, `206`, ETag, Last-Modified, `If-Range` đều hoạt động | Đã kiểm chứng trên repo Gcenx; repo WinNest chưa kiểm chứng |
| Giới hạn tần suất | Theo tài liệu GitHub: 403 hoặc 429, `retry-after`, `x-ratelimit-remaining`, `x-ratelimit-reset`. Tài liệu không nói gì về giới hạn tần suất khi tải release asset | Từ tài liệu; không thử kích hoạt |
| Phân loại thư viện | Mục 7 và 9.3. Khi chạy `wineboot --init`, mọi thư viện được nạp đều nằm trong gói hoặc trong macOS; không có thư viện nào người dùng phải tự cài ngoài Rosetta 2 | Đã kiểm chứng cho `wineboot`; Notepad chưa chạy được nên phần đồ họa chưa kiểm chứng |
| Chạy Notepad (AC-13) | Lần chạy lại (mục 9.5): `notepad.exe` chạy liên tục hơn 60 giây, `winemac.drv` được nạp. Lần đầu thất bại vì chỉ chờ 10 giây trong lúc `wineboot` chạy. Human chạy trong Terminal: **cửa sổ Notepad hiện ra** (mục 9.6) | Cửa sổ và gõ tiếng Việt có dấu đã kiểm chứng (Human quan sát). Font khó đọc: cần cải thiện. Exit code khi đóng bình thường **chưa kiểm chứng** |

## 2. File đã tải

| Mục | Giá trị |
| :--- | :--- |
| Tên file | `wine-devel-11.21-macos-x64.tar.xz` |
| Nguồn | `https://github.com/Gcenx/macOS_Wine_builds/releases/download/11.21/wine-devel-11.21-macos-x64.tar.xz` |
| Bản phát hành | `11.21`, `published_at` 2026-10-31T12:50:09Z, không phải pre-release |
| Dung lượng | 225.612.636 byte, khớp `Content-Length` và API |
| SHA-256 GitHub công bố (trường `digest` của API) | `9909b486657e10ab66c7279371ae1f990345b596b3b1b3a0cf21f28af24fa0ce` |
| SHA-256 tính được (`shasum -a 256`) | `9909b486657e10ab66c7279371ae1f990345b596b3b1b3a0cf21f28af24fa0ce` — **khớp** |
| Phiên bản trong gói | `CFBundleShortVersionString` = `11.21` (đọc từ Info.plist, không chạy `wine --version`) |
| Định dạng | `xz`: 1 stream, 6 block; tar có 6.197 mục, không có đường dẫn tuyệt đối hay `../` |

**Asset được cập nhật sau ngày phát hành.** API báo asset có `updated_at` 2026-11-30T08:14:55Z, trong khi bản phát hành đăng ngày 2026-10-31. Máy chủ file trả `Last-Modified: Sat, 31 Oct 2026 12:47:24 GMT`, và SHA-256 khớp giá trị GitHub đang công bố. Có thể chỉ metadata của asset đổi, nhưng **chưa kiểm chứng**: không có bản SHA-256 nào ghi trước ngày 2026-11-30 để so. Hệ quả cho WinNest là phải ghim theo SHA-256 (REQ-013), không dựa vào tên file hay số phiên bản. Khi nhóm ghim bản, nên lưu lại SHA-256 tại thời điểm ghim làm bằng chứng.

## 3. V1 — binary `wine` hay `wine64`

- `bin/` có `wine` (35.984 byte) và `wineserver` (596.768 byte). **Không có `wine64`.**
- `msidb`, `msiexec`, `notepad`, `regedit`, `regsvr32`, `wineboot`, `winecfg`, `wineconsole`, `winedbg`, `winefile`, `winemine`, `winepath` đều là symlink trỏ tới `wine`.
- `file`: `bin/wine` và `bin/wineserver` đều là `Mach-O 64-bit executable x86_64`.
- `lib/wine/` có `x86_64-unix/`, `x86_64-windows/` và `i386-windows/` (có hỗ trợ phần mềm Windows 32-bit).
- Chữ ký: `wine`, `wineserver`, `libMoltenVK.dylib` đều ký ad-hoc (`Signature=adhoc`, `TeamIdentifier=not set`). Điểm này liên quan đến V2 (notarize), chưa kiểm chứng.
- Đã chạy `bin/wine --version` (mục 9.2): exit 0, in `wine-11.21`.

Kết luận cho PLAN: lệnh khởi chạy là `<wineRoot>/bin/wine`, với `wineRoot = <gốc giải nén>/Wine Devel.app/Contents/Resources/wine`.

## 4. V4 — bố cục thư mục

```text
Wine Devel.app/
└── Contents/
    ├── Info.plist              # CFBundleShortVersionString 11.21, LSMinimumSystemVersion 10.15
    ├── MacOS/wine              # launcher của Gcenx (mở Terminal qua AppleScript); WinNest không dùng
    └── Resources/
        ├── start/bin/
        └── wine/               # wineRoot
            ├── bin/            # wine, wineserver, symlink
            ├── lib/            # dylib đi kèm, GStreamer.framework, wine/{x86_64-unix,x86_64-windows,i386-windows}
            └── share/          # wine/{fonts,gecko,mono,nls,winmd,wine.inf}, vulkan/icd.d/MoltenVK_icd.json
```

| Thư mục | Dung lượng (`du -sh`) |
| :--- | :--- |
| `wine/bin` | 620 KiB |
| `wine/lib` | 517 MiB, trong đó `lib/wine` 307 MiB và `GStreamer.framework` 150 MiB |
| `wine/share` | 375 MiB (có `gecko` và `mono` đi kèm) |
| Tổng `Wine Devel.app` | **893 MiB** (`du -sk`: 914.736 KiB) |

Gói nằm trong một `.app` của Gcenx, không phải cây `bin/lib/share` ở gốc archive. PLAN phải dùng đúng tiền tố `Wine Devel.app/Contents/Resources/wine`, hoặc sắp xếp lại sau khi giải nén. Đây là quyết định thiết kế của PLAN.

## 5. macOS tối thiểu, đọc từ binary

Quét `LC_BUILD_VERSION` / `LC_VERSION_MIN_MACOSX` của 101 file Mach-O trong gói. Số file có trường này, theo minos:

| minos | Số file |
| :--- | :--- |
| 10.11 | 1 |
| 10.13 | 10 |
| 10.14 | 28 |
| 10.15 | 33, gồm `bin/wine`, `bin/wineserver` |
| **26.0** | **1: `lib/libvulkan.1.4.350.dylib` (sdk 26.5)** |

- Ghi chú phát hành của Gcenx: "macOS Catalina and greater", khớp minos 10.15.
- Kiến trúc: 67 file chỉ có x86_64, 1 file x86_64 + arm64 (`libMoltenVK.dylib`). Wine phải chạy qua Rosetta 2 trên máy chip Apple, đúng giả định của REQ-003.
- **Chưa kiểm chứng:** trên macOS thấp hơn 26, Wine có nạp được `libvulkan` hay không, và nếu không nạp được thì chỉ mất Vulkan (tính năng phụ) hay ảnh hưởng nặng hơn. `win32u.so` nạp `libvulkan.1.dylib` lúc chạy, không liên kết cứng (mục 7).

Hệ quả cho Architecture Profile: Wine không giới hạn macOS tối thiểu của WinNest dưới mức 10.15. Deployment target của WinNest sẽ do Swift 6/SwiftUI và macOS nhóm thử quyết định. Ngoại lệ `libvulkan` cần làm rõ trước khi chốt (mục 9).

## 6. Dung lượng để ghim (REQ-004, REQ-005)

| Giá trị | Số đo | Nguồn |
| :--- | :--- | :--- |
| Dung lượng tải | 225.612.636 byte | API, `Content-Length`, `ls -l` |
| Dung lượng giải nén (khối tar) | 1.036.746.240 byte | `xz -l` |
| Dung lượng thực tế trên đĩa | 914.736 KiB (893 MiB) | `du -sk` trên APFS, máy này |

Số dùng để ghim vào WinNest do PLAN chọn. Nên dùng số lớn hơn (khối tar) làm ngưỡng kiểm tra đĩa cho an toàn. Đĩa máy này còn khoảng 13 GiB sau khi giải nén.

## 7. Thư viện

### 7.1 Liên kết lúc build (`otool -L`)

- `bin/wine`: chỉ `/usr/lib/libSystem.B.dylib`.
- `bin/wineserver`: `@rpath/libinotify.0.dylib` (đi kèm trong `lib/`) và `libSystem`.
- 28 module `lib/wine/x86_64-unix/*.so` đều liên kết `@rpath/ntdll.so`; các module đồ họa liên kết thêm `@rpath/win32u.so`.
- Thư viện ngoài liên kết cứng, đều đã tìm thấy trong gói:

| Module | Thư viện | Vị trí trong gói |
| :--- | :--- | :--- |
| `winegstreamer.so` | `libgstreamer-1.0`, `libgstbase`, `libgstaudio`, `libgstvideo`, `libgsttag`, `libglib-2.0`, `libgobject-2.0`, `libintl.8` | `lib/GStreamer.framework/...`, `lib/libintl.8.dylib` |
| `winedmo.so` | `libavcodec.61`, `libavformat.61`, `libavutil.59` (FFmpeg) | `lib/GStreamer.framework/Versions/1.0/lib/` |
| `winebus.so` | `libinotify.0` | `lib/` |

- `LC_RPATH` của `winegstreamer.so` và `winedmo.so` có cả `/Library/Frameworks/GStreamer.framework/Libraries` ngoài đường dẫn trong gói. Máy này không có đường dẫn đó.
- Rà mọi `@rpath/...` của các dylib trong `lib/`: **không có phụ thuộc nào thiếu**.
- Framework hệ thống được liên kết: CoreFoundation, Security, IOKit, CoreServices, ApplicationServices, AppKit, SystemConfiguration, QuartzCore, PCSC, OpenGL, OpenCL, Metal, Foundation, DiskArbitration, CoreText, CoreMIDI, CoreGraphics, CoreAudio, Carbon, AudioUnit, AudioToolbox. Tất cả có sẵn trong macOS.

### 7.2 Nạp lúc chạy (tên tìm thấy bằng `strings`, chưa quan sát khi chạy)

| Module | Thư viện nạp lúc chạy | Có trong gói? |
| :--- | :--- | :--- |
| `win32u.so`, `dwrite.so` | `libfreetype.6.dylib` (font) | Có |
| `win32u.so` | `libvulkan.1.dylib` → MoltenVK qua `share/vulkan/icd.d/MoltenVK_icd.json` | Có (`libvulkan` minos 26.0) |
| `crypt32.so`, `secur32.so` | `libgnutls.30.dylib` (TLS, mã hóa) | Có |
| `winebus.so` | `libSDL2-2.0.0.dylib` (tay cầm) | Có |
| `localspl.so`, `winspool.so` | `libcups.2.dylib` (in ấn) | Không. macOS có CUPS, nhưng **chưa kiểm chứng** vì file không nằm trên đĩa (có thể nằm trong dyld shared cache) |
| `odbc32.so` | `libodbc.dylib` (ODBC) | Không. Không thấy trên máy này |
| `winemac.so` | CoreGraphics, IOKit, OpenGL (framework hệ thống) | Hệ thống |

Danh sách thật các thư viện Wine nạp lúc chạy chỉ xác định được khi chạy Wine (ví dụ dùng `DYLD_PRINT_LIBRARIES=1`). **Chưa kiểm chứng.**

### 7.3 Phân loại đề xuất (chưa kiểm chứng khi chạy)

| Nhóm | Thành phần | Ghi chú cho SPEC |
| :--- | :--- | :--- |
| Bắt buộc, ngoài gói, người dùng có thể phải cài | Rosetta 2 | Đã có REQ-003 |
| Bắt buộc, có sẵn trong macOS | Các framework hệ thống ở 7.1 | Không cần người dùng cài |
| Bắt buộc, đi kèm gói | `bin/wine`, `bin/wineserver`, `lib/wine/**`, `libinotify`, `libfreetype` (đề xuất), `share/wine/nls`, `share/wine/wine.inf` | Đề xuất đưa vào "file bắt buộc của runtime" của REQ-020, không phải "thư viện" của REQ-014 |
| Phụ, đi kèm gói | GStreamer, FFmpeg (âm thanh, video), `libvulkan` + MoltenVK (Vulkan), `libgnutls` (TLS), SDL2 (tay cầm), `gecko` (HTML), `mono` (.NET) | Thiếu thì một số tính năng không chạy |
| Phụ, không đi kèm | `libcups` (in ấn), `libodbc` (ODBC), GStreamer hệ thống trong `/Library/Frameworks` | Thiếu thì tính năng tương ứng không chạy |

**Phát hiện ảnh hưởng SPEC:** ngoài Rosetta 2, phân tích tĩnh không tìm thấy thư viện bắt buộc nào người dùng phải tự cài. Nếu kết quả chạy thật xác nhận điều này, danh sách "thư viện bắt buộc" của REQ-014 sẽ rỗng, và phần "thiếu file" sẽ do REQ-020 xử lý. Việc này có thể cần `/sdd-update` cho SPEC; Human quyết định sau khi có kết quả chạy.

## 8. V5 — GitHub Releases

### 8.1 Kết quả đo (3 request, 2026-12-04)

| # | Request | Kết quả |
| :--- | :--- | :--- |
| 1 | `HEAD` địa chỉ release | `302` sang `release-assets.githubusercontent.com/...`, rồi `200`; `Accept-Ranges: bytes`; `ETag: "0x8DF374D1CEDE603"`; `Last-Modified: Sat, 31 Oct 2026 12:47:24 GMT`; `Content-Length: 225612636` |
| 2 | `GET`, `Range: bytes=0-1023` | `206`; `Content-Range: bytes 0-1023/225612636`; nhận 1.024 byte, bắt đầu bằng chữ ký `xz` |
| 3 | `GET`, `Range: bytes=1024-2047`, `If-Range: "0x8DF374D1CEDE603"` | `206`; `Content-Range: bytes 1024-2047/225612636` |

Thêm một lần tải toàn bộ file: `200`, cùng ETag và Last-Modified.

- Địa chỉ đích sau chuyển hướng có tham số ký và thời hạn (`se`, `sig`, `jwt`, …). Link đích hết hạn sau một thời gian. Khi tải tiếp, WinNest phải gọi lại địa chỉ `github.com/.../releases/download/...`, không lưu link đích. Thời hạn cụ thể **chưa kiểm chứng**.
- Các phản hồi từ máy chủ file không có header `x-ratelimit-*` hay `retry-after`.

**Giới hạn của bằng chứng:** mọi kết quả trên đo trên repo **Gcenx**. WinNest sẽ tải từ GitHub Releases **của repo WinNest** (CONTEXT Q1). Hai repo dùng chung hạ tầng GitHub nên khả năng hành vi giống nhau là cao, nhưng đây chỉ là bằng chứng gián tiếp. Phải đo lại 3 request trên khi repo WinNest có release thật. Ngoài ra, chỉ đo một lần, từ một mạng, tại một thời điểm.

### 8.2 Giới hạn tần suất, theo tài liệu chính thức

Nguồn: `https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api`, `https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api`, `https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases` (đọc ngày 2026-12-04).

- REST API, chưa đăng nhập: "The primary rate limit for unauthenticated requests is 60 requests per hour", tính theo địa chỉ IP. Header: `x-ratelimit-limit`, `x-ratelimit-remaining`, `x-ratelimit-used`, `x-ratelimit-reset` (epoch UTC, giây), `x-ratelimit-resource`. Request API metadata trong lần kiểm chứng này thấy đúng `x-ratelimit-limit: 60`.
- Khi vượt giới hạn: "you will receive a 403 Forbidden or 429 Too Many Requests response, and the x-ratelimit-remaining header will be 0".
- Cách chờ theo tài liệu:
  - Có `retry-after`: chờ đúng số giây đó.
  - `x-ratelimit-remaining` bằng 0: chờ tới thời điểm `x-ratelimit-reset`.
  - Không có cả hai: "wait for at least one minute before retrying"; lỗi lặp lại thì tăng thời gian chờ theo cấp số nhân.
  - Tài liệu cảnh báo tiếp tục gửi request khi đang bị giới hạn có thể khiến integration bị chặn.
- Release asset: "Each file included in a release must be under 2 GiB. There is no limit on the total size of a release, nor bandwidth usage." **Tài liệu không nói địa chỉ `releases/download/...` có chịu giới hạn tần suất của REST API hay không.**

### 8.3 Đề xuất danh sách dấu hiệu giới hạn tần suất cho REQ-021 (W-09)

Dựa trên tài liệu, chưa quan sát thực tế trên địa chỉ tải file:

1. HTTP 429.
2. HTTP 403 kèm `retry-after`.
3. HTTP 403 kèm `x-ratelimit-remaining: 0`; thời gian chờ là `x-ratelimit-reset` trừ thời điểm hiện tại.

Tài liệu khuyên trường hợp không có header thời gian thì chờ ít nhất 60 giây. Theo REQ-021, trường hợp này là "không xác định được thời gian chờ": không tự thử lại, hiện nút "Thử lại". Hai cách này không mâu thuẫn. Danh sách trên cần Human chấp nhận và có thể đưa vào SPEC qua `/sdd-update`.

## 9. Chạy Wine (Human cho phép ngày 2026-12-04)

### 9.1 Điều kiện chạy

- `WINEPREFIX=/private/tmp/claude-501/s/111709352472/scratchpad/wine-verify/prefix` (thư mục tạm). `~/.wine` không tồn tại trước và sau khi chạy.
- `WINEDLLOVERRIDES="winemenubuilder.exe=d"` để không tạo lối tắt trên máy.
- Trước khi chạy: Rosetta 2 đã có sẵn (`/Library/Apple/usr/libexec/oah/libRosettaRuntime` tồn tại, `oahd` đang chạy); không có tiến trình Wine nào.
- Agent không thấy hộp thoại cài Rosetta hay hộp thoại xin quyền nào của macOS. Agent không nhìn được màn hình, nên **chưa kiểm chứng** việc macOS có hiện hộp thoại nào hay không.
- Log nằm trong thư mục `run/` cạnh prefix, ngoài repository.

### 9.2 Kết quả từng lệnh

| # | Lệnh | Kết quả |
| :--- | :--- | :--- |
| 1 | `bin/wine --version` | exit 0, in `wine-11.21`. Không tạo prefix, không còn tiến trình sau khi chạy |
| 2 | `DYLD_PRINT_LIBRARIES=1 bin/wine wineboot --init`, rồi `wineserver -w` | exit 0. Tạo prefix 333 MiB. Một số dòng `err:` thường gặp khi tạo prefix (`ole:start_rpcss`, `setupapi` với `winebth.sys`); không có lỗi chặn |
| 3 | `DYLD_PRINT_LIBRARIES=1 bin/wine notepad`, chờ khoảng 10 giây, rồi `wineserver -k` | Sau khoảng 10 giây **không có tiến trình Notepad**, chỉ còn `wineserver`. `winemac.so` (driver giao diện macOS) không được nạp. Lỗi duy nhất ngoài log `dyld` là `winemenubuilder.exe` không chạy, đúng như đã tắt. Exit code của Notepad không ghi lại được |

Sau `wineserver -k`: exit 0, không còn tiến trình Wine hay Notepad nào (`pgrep`).

**AC-13 chưa đạt trên máy này, chưa rõ nguyên nhân.** Vài khả năng, đều **chưa kiểm chứng**:
- Notepad thoát sớm vì lỗi không in ra ở mức log mặc định.
- Tiến trình chạy trong môi trường không có quyền mở cửa sổ.
- Chờ 10 giây chưa đủ.

Muốn xác định nguyên nhân phải chạy lại với log chi tiết (ví dụ `WINEDEBUG=+process,+loaddll`) và ghi exit code. Việc này cần Human cho phép.

### 9.3 Thư viện thật sự được nạp khi `wineboot --init`

Theo `DYLD_PRINT_LIBRARIES`:

- Module Unix: `ntdll.so`, `win32u.so`, `winemac.so`, `winebus.so`, `winedmo.so`, `winegstreamer.so`, `crypt32.so`, `dnsapi.so`, `localspl.so`, `mountmgr.so`, `nsiproxy.so`, `avicap32.so`, `wineps.so`, `winspool.so`, `ws2_32.so`.
- Thư viện trong gói được nạp: `libfreetype`, `libgnutls` (cùng `libnettle`, `libhogweed`, `libgmp`, `libtasn1`, `libidn2`, `libunistring`, `libp11-kit`), `libSDL2`, `libvulkan.1.4.350` (minos 26.0), `libMoltenVK`, `libinotify`, `libintl`, `libiconv`, `libffi`, `libpng16`, `libz`, `libzstd`, `libbz2`, `libbrotli*`, `libMacportsLegacySupport`, GStreamer (`libgstreamer`, `libgstbase`, `libgstaudio`, `libgstvideo`, `libgsttag`, `libglib`, `libgobject`, `libgmodule`, `liborc`, `libpcre2-8`) và FFmpeg (`libavcodec`, `libavformat`, `libavutil`, `libswresample`).
- Ngoài gói: chỉ `/usr/lib/libcups.2.dylib` (có trong macOS, nạp được) và các framework hệ thống.
- **Không có thư viện nào được nạp từ ngoài gói và ngoài macOS.** `libodbc` không được nạp (chỉ cần khi phần mềm dùng ODBC).

Kết luận cập nhật cho mục 7.3:
- `libcups` có sẵn trong macOS 26.3: **đã kiểm chứng** trên máy này.
- Không có thư viện nào người dùng phải tự cài ngoài Rosetta 2: **đã kiểm chứng cho `wineboot`**.
- Phần nạp khi mở cửa sổ (Notepad) **chưa kiểm chứng**, vì Notepad chưa chạy được.

### 9.4 Liên kết trong prefix tới thư mục thật

Wine tự tạo các liên kết sau khi `wineboot --init`. Đây là hành vi mặc định của Wine, không phải do Agent tạo:

| Trong prefix | Trỏ tới |
| :--- | :--- |
| `dosdevices/z:` | `/` (toàn bộ ổ đĩa) |
| `drive_c/users/<user>/Desktop` | `~/Desktop` |
| `drive_c/users/<user>/Documents` | `~/Documents` |
| `drive_c/users/<user>/Downloads` | `~/Downloads` |
| `drive_c/users/<user>/Music` | `~/Music` |
| `drive_c/users/<user>/Pictures` | `~/Pictures` |
| `drive_c/users/<user>/Videos` | `~/Movies` |

- Agent **không xóa** prefix. Muốn xóa thì không được xóa đệ quy theo liên kết; phải gỡ các liên kết trước, hoặc dùng lệnh xóa không đi theo symlink, rồi kiểm tra lại.
- Ảnh hưởng cho PLAN (ghi chú, chưa phải quyết định):
  - "Xóa phần cài dở" (REQ-022) và mọi thao tác dọn dẹp prefix phải không đi theo liên kết, nếu không có thể xóa nhầm dữ liệu thật trong thư mục home.
  - Phần mềm Windows chạy trong prefix có thể đọc và ghi các thư mục thật này cùng toàn bộ ổ đĩa qua `Z:`. PLAN cần quyết định giữ hành vi mặc định của Wine hay giới hạn lại. Đây là vấn đề quyền riêng tư và an toàn dữ liệu.

### 9.5 Chạy lại Notepad với log chi tiết (Human cho phép)

- Điều kiện giữ nguyên như 9.1, thêm `WINEDEBUG=+process,+loaddll`. Script: `/private/tmp/claude-501/s/111709352472/scratchpad/run-notepad.sh`; log: `run/4-notepad-debug.{env,err,out,result}`.
- Phiên của Agent: `launchctl managername` = `Aqua` (phiên giao diện của người dùng đã đăng nhập), không có sandbox ứng dụng, không qua SSH.
- Kết quả:
  - Log cho thấy thứ tự: `wineboot.exe --init` chạy trước (khởi động `services.exe`, `winedevice.exe`, `plugplay.exe`, `svchost.exe`), sau đó mới tạo `notepad.exe`.
  - `notepad.exe`, `user32.dll`, `gdi32.dll`, `comctl32.dll` (v6) và `winemac.drv` được nạp trong tiến trình Notepad. `explorer.exe` cũng nạp `winemac.drv`.
  - Sau 70 giây, `C:\windows\system32\notepad.exe` vẫn chạy (đã chạy khoảng 62 giây, tức bắt đầu khoảng 8–10 giây sau lệnh).
  - Agent chạy `wineserver -k`; tiến trình `wine` kết thúc với exit code 1. Exit code này do bị dừng, không phải lỗi của Notepad. Sau đó không còn tiến trình Wine nào.

**Nguyên nhân lần chạy 3 thất bại (mục 9.2):**
- Có bằng chứng: Notepad chỉ được tạo sau khi `wineboot --init` chạy xong, mất khoảng 8–10 giây trên máy này. Lần 3 chỉ chờ khoảng 10 giây và tìm theo tên `notepad` hoặc `/bin/wine`, nên không thấy `wineboot.exe` đang chạy. `winemac.so` chưa được nạp vì Notepad chưa bắt đầu.
- Suy đoán ban đầu "`wineboot` chạy lại ở lần 4 vì lần 3 bị dừng giữa chừng" **bị bác bỏ**: lần 5 (Human chạy trong Terminal, sau khi lần 4 đã kết thúc sạch) cũng chạy `wineboot.exe --init` trước Notepad. Cả 3 lần chạy Notepad đều có bước này, nên nó xảy ra mỗi khi bắt đầu một phiên `wineserver` mới, không phải do lỗi lần trước.

**Khả năng phiên của Agent không mở được cửa sổ:** phiên là `Aqua` và `winemac.drv` đã nạp không lỗi. Kết quả so sánh với lần chạy trong Terminal ở mục 9.6.

Lệnh để Human tự chạy trong Terminal (cùng prefix và điều kiện; đóng cửa sổ Notepad bằng tay rồi chạy dòng cuối):

```bash
export WINEPREFIX="/private/tmp/claude-501/s/111709352472/scratchpad/wine-verify/prefix"
export WINEDLLOVERRIDES="winemenubuilder.exe=d"
export WINEDEBUG="+process,+loaddll"
"/private/tmp/claude-501/s/111709352472/scratchpad/wine-verify/extract/Wine Devel.app/Contents/Resources/wine/bin/wine" notepad 2> "/private/tmp/claude-501/s/111709352472/scratchpad/wine-verify/run/5-notepad-terminal.err"; echo "exit=$?"
"/private/tmp/claude-501/s/111709352472/scratchpad/wine-verify/extract/Wine Devel.app/Contents/Resources/wine/bin/wineserver" -k
```

**Ghi chú cho PLAN (chưa phải quyết định):**
- Mỗi khi bắt đầu một phiên `wineserver` mới, `wineboot --init` chạy trước ứng dụng và làm chậm khoảng 8–10 giây. Đo trên một máy.
- Khi kiểm tra "Wine không khởi động được", không được kết luận lỗi chỉ dựa vào việc không thấy tiến trình ứng dụng sau vài giây.

### 9.6 So sánh với lần Human chạy trong Terminal

- Human chạy đúng lệnh ở mục 9.5 trong Terminal và báo **cửa sổ Notepad có hiện ra**.
- Gõ tiếng Việt có dấu trong Notepad: **hiển thị đúng** (Human báo ngày 2026-12-04).
- **Font chữ khó đọc** (Human báo): ghi là điểm cần cải thiện. **Chưa tìm nguyên nhân.**
- Exit code khi đóng Notepad bình thường: Human không ghi lại, **chưa kiểm chứng**.
- Lúc Agent kiểm tra (03:30 và 03:37), các tiến trình từ lần chạy của Human vẫn còn: `wineserver`, `services.exe`, hai `winedevice.exe`, `plugplay.exe`, `svchost.exe`, `conhost.exe`, `explorer.exe`, `rpcss.exe`, `start.exe` và `notepad.exe`. Agent **không dừng** chúng vì không phải do Agent khởi chạy; chờ Human quyết định.
- So log `run/5-notepad-terminal.err` (779 dòng) với `run/4-notepad-debug.err` (586 dòng):

| Tiêu chí | Lần 4 (phiên Agent) | Lần 5 (Terminal của Human) |
| :--- | :--- | :--- |
| `wineboot.exe --init` chạy trước | Có | Có |
| Tạo tiến trình `notepad.exe` | Có | Có |
| `winemac.drv` được nạp (Notepad và explorer) | Có | Có |
| Số DLL khác nhau được nạp | 53 | 54 |
| DLL chỉ có ở một bên | Không có | `conhost.exe` |
| Dòng `err:` | Chỉ lỗi `winemenubuilder` (đã tắt có chủ ý) | Giống lần 4 |

- `conhost.exe` chỉ có ở lần 5. **Suy đoán, chưa kiểm chứng:** Terminal cấp một terminal thật (tty) nên Wine mở console host; phiên Agent ghi stdout/stderr ra file nên không cần.
- Kết luận: hai lần chạy giống nhau ở mọi điểm liên quan tới giao diện. Log không cho thấy phiên của Agent có gì khác khiến không mở được cửa sổ. Việc cửa sổ hiện ra **ở phiên Agent** vẫn chưa ai quan sát, nhưng không có bằng chứng nào cho thấy khác với Terminal.

### 9.7 Chưa làm

- Exit code khi đóng Notepad bình thường: chưa kiểm chứng.
- Font chữ khó đọc trong Notepad: cần cải thiện, chưa tìm nguyên nhân. Ghi chú cho PLAN.

- Thử trên macOS thấp hơn 26 để xem ảnh hưởng của `libvulkan` minos 26.0: chưa có máy. Human chọn deployment target 26.0 cho bản đầu.

## 10. Trạng thái gate

| Gate | Trạng thái |
| :--- | :--- |
| V1 (trước PLAN) | Đã kiểm chứng (tĩnh và `wine --version`) |
| V4 (trước PLAN) | Đã kiểm chứng |
| V5 (trước PLAN) | Đã kiểm chứng trên repo Gcenx; repo WinNest chưa kiểm chứng; giới hạn tần suất của địa chỉ tải file chưa có tài liệu |
| Phân loại thư viện (trước PLAN) | Đã kiểm chứng cho `wineboot`; phần giao diện chưa kiểm chứng vì Notepad chưa chạy được |
| Chạy Notepad (AC-13) | Cửa sổ hiện ra, gõ tiếng Việt có dấu đúng (Human quan sát); font khó đọc cần cải thiện; exit code chưa kiểm chứng |
| Deployment target (Architecture Profile) | Human chọn 26.0 cho bản đầu (lý do: `libvulkan` minos 26.0, chỉ có máy 26.3); ghi vào profile, còn PENDING |
| V2 (trước phát hành) | Chưa làm; ghi nhận binary đang ký ad-hoc |

## AI Agent Recommendation
- Status: PENDING HUMAN REVIEW
- Scope: kiểm chứng V1, V4, V5 và phân loại thư viện cho `embed-wine`, bản Gcenx `wine-devel-11.21-macos-x64.tar.xz`
- Recommendation: Chấp nhận V1, V4 và kết quả phân loại thư viện cho `wineboot`. Chấp nhận V5 có điều kiện, phải đo lại trên repo WinNest khi có release. Human đã xác nhận cửa sổ Notepad hiện ra và gõ tiếng Việt có dấu đúng; font khó đọc cần cải thiện. Xem xét mâu thuẫn giữa deployment target 26.0 và REQ-001/AC-01. REQ-021 giữ nguyên theo quyết định Human; PLAN xử lý theo SPEC mục 9.
- Evidence: SHA-256 khớp; `file`, `otool -l`, `otool -L`, `lipo`, `codesign -dv`, `strings`, `du`, `xz -l` trên gói đã giải nén; 3 request V5 và 1 lần tải đầy đủ; tài liệu GitHub ở 8.2; 3 lệnh Wine và log `DYLD_PRINT_LIBRARIES` ở mục 9.
- Risks and assumptions: Font trong Notepad khó đọc, chưa rõ nguyên nhân; exit code khi đóng bình thường chưa kiểm chứng. Prefix mặc định liên kết tới thư mục home và toàn ổ đĩa. `libvulkan` minos 26.0 có thể ảnh hưởng máy chạy macOS thấp hơn 26. Asset được cập nhật sau ngày phát hành. Bằng chứng V5 là gián tiếp. Thư mục tạm có thể bị xóa khi khởi động lại máy.
- Alternatives considered: Chọn bản `wine-staging-11.21` (không chọn vì CONTEXT ghi dùng bản phát triển mới nhất); thử kích hoạt giới hạn tần suất (không làm theo chỉ đạo Human).
- Required human decision: Chấp nhận kết quả V1, V4, V5 và phân loại thư viện; xác nhận ghi nhận font khó đọc là điểm cần cải thiện cho PLAN; quyết định cách xử lý mâu thuẫn deployment target với REQ-001/AC-01.

## Human Final Review
- Status: APPROVED
- Decision: Chap nhan ket qua V1, V4, V5 va phan loai thu vien trong gioi han bao cao neu; V5 phai do lai tren release cua WinNest; font kho doc va exit code chua kiem chung de lai
- Reviewer: nang
- Reviewed at: 2026-12-04T03:46:46+07:00
- Follow-up: Duyet Architecture Profile
