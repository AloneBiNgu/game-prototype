---
name: game-prototype
description: Biến một ý tưởng game ngắn thành prototype Roblox chơi được trọn một ván, có core loop, gameplay, bot, thắng thua và phản hồi rõ ràng, rồi nâng cấp từng mốc. Dùng khi người dùng muốn dựng, thử hoặc chứng minh một ý tưởng game mới ("làm game...", "prototype", "biến ý tưởng này thành game", "game jam", "make a playable prototype"). Không dùng để sửa một game đã có quy trình riêng.
---

# Từ một câu ý tưởng đến game chơi được

Đích đến: một người mở file, nhấn Play, hiểu phải làm gì, chơi trọn một ván với bot và muốn chơi ván nữa. Chưa đạt đích này thì chưa làm đồ họa đẹp, thêm kỹ năng hay map lớn.

Đúc kết từ Bellwind. Ở đó tám phép đã có hình được duyệt trước khi có đòn đánh cơ bản, và riêng hình của một phép mất khoảng sáu giờ. Khi vòng đánh nhau đã rõ, phần lõi chỉ mất khoảng 41 phút.

## Cần có

Kiểm tra trước khi bắt đầu, thiếu gì thì nói người dùng cài:

- Windows, Roblox Studio đã đăng nhập và bật máy chủ MCP (trong phần cài đặt của Assistant).
- Python 3.11 trở lên, `pip install "mcp<2"`.
- `rokit add --global rojo-rbx/rojo` và `rokit add --global lune-org/lune`.

`<skill>` bên dưới là thư mục chứa file này. Các đường dẫn `prototypes/dao-tan/...` trỏ tới game mẫu Đảo Tan, không đi kèm skill: không có thì làm theo phần mô tả. Skill mới được thử với một game đấu trường theo ván. Thể loại khác (tycoon, obby, mô phỏng) thì giữ các mốc nhưng tự thiết kế lại vòng ván và `tests/loop.luau`.

## Mốc 0 · Chốt ý tưởng

Viết bản tóm tắt, điền sẵn mọi ô bằng lựa chọn của bạn, rồi đưa người dùng sửa **một lần**:

- **Một câu:** người chơi là ai, làm gì, để được gì.
- **Vài giây một lần** người chơi làm gì? Đây là động từ chính, chỉ một.
- **Một ván:** bắt đầu thế nào, căng dần nhờ đâu, thắng và thua khi nào, dài bao lâu (60 đến 120 giây).
- **Đối thủ:** bot, môi trường hay người khác. Góc máy nào.
- **Khoảnh khắc đáng nhớ:** tả bằng ba đến năm bước người chơi nhìn thấy.
- **Không làm:** những thứ để ngoài bản này.
- **Phong cách hình:** đưa 2 đến 3 hướng khác hẳn nhau, sinh ra từ chính ý tưởng này, để người dùng chọn hoặc tự tả. Mỗi hướng ghi kiểu khối, 5 đến 6 màu, ánh sáng, phông chữ và một ảnh hoặc game tham khảo. Đừng lấy phong cách của Bellwind, Đảo Tan hay game khác trong dự án nếu họ không yêu cầu. Mốc 1 chỉ dùng bảng màu này trên khối đơn giản.

Chỉ hỏi những điều làm đổi cả game: thể loại, động từ chính, đánh với ai. Đừng tự suy ra chế độ, kẻ địch hay cốt truyện mà người dùng chưa nói. Không có ai trả lời thì dùng phương án điền sẵn và ghi rõ là giả định.

Trước khi viết mã, tính nhẩm: khoảnh khắc đó có xảy ra trong một ván bình thường không? Đối thủ có đủ thời gian phản ứng không? Quãng đường chia tốc độ cho ra bao nhiêu giây? Ghi phép tính vào bản tóm tắt.

Ghi tất cả vào `BRIEF.md` của game.

## Mốc 1 · Chơi được trọn ván

Chép `template/` trong thư mục skill này sang `prototypes/<ten-game>/` và đổi `name` trong `default.project.json` thành tên riêng, không trùng game khác. Dùng Part và màu phẳng.

- `src/shared/Rules.luau`: mọi con số (máu, tốc độ, hồi chiêu, thời lượng) nằm một chỗ.
- `src/server/Main.server.luau`: dựng map bằng mã, giữ luật và vòng ván. Server quyết định trúng, điểm, thắng thua. Client chỉ xin làm.
- `src/client/Main.client.luau`: phím bấm, góc máy, HUD, hình và tiếng.

Đầy hơn khoảng 300 dòng thì tách file theo việc.

**Hợp đồng vòng ván**, để bài thử, HUD và agent khác cùng dựa vào. Đặt thuộc tính trên `ReplicatedStorage`:

| Thuộc tính | Giá trị |
|---|---|
| `Phase` | `Waiting` → `Countdown` → `Playing` → `Results` → `Countdown` |
| `Round` | số ván, tăng khi vào `Playing` |
| `TimeLeft` | giây còn lại. Server tự trừ dần từ chính thuộc tính này, nên bài thử rút ngắn được |
| `Result` | câu kết quả, đặt trước khi vào `Results` |

Đặt `TimeLeft` trước `Phase`. Bài thử mẫu cần: vào `Playing` trong 20 giây, `Results` cộng `Countdown` dưới 30 giây, người chơi có Character với Humanoid.

Trạng thái khác mà HUD hoặc bài thử cần (máu, điểm, hồi chiêu) cũng là thuộc tính trên người chơi và bot.

Bắt buộc có trong mốc này:

- Bot theo cùng luật, dùng cùng hàm gây tác động với người chơi. Một người phải chơi được cả ván.
- Thắng, thua và hòa đều tới được. Ván sau tự bắt đầu.
- HUD tối thiểu: mục tiêu, thời gian, kết quả và phím cần bấm.
- Chỗ sinh ra không nằm trong vật cản, ngoài trời, không sát bot. Đợi nhân vật nạp xong mới tính vào ván.
- Kiểm tra mọi thứ client gửi lên: kiểu, tầm, hồi chiêu, còn sống không.

Vòng lặp làm việc, chạy trong thư mục game:

```
python -X utf8 "<skill>/scripts/studio.py" open      # kiểm cú pháp, dựng bản mới, mở Studio
python -X utf8 "<skill>/scripts/studio.py" test      # chạy tests/loop.luau trong Play thật
python -X utf8 "<skill>/scripts/studio.py" shot a.png 3 W   # chờ vào ván, giữ W 3 giây rồi chụp
python -X utf8 "<skill>/scripts/studio.py" film a.mp4    # quay trong lúc chạy kịch bản tests/film.luau, dưới 30 giây
python -X utf8 "<skill>/scripts/studio.py" pvp           # hai người giả lập, kịch bản tests/pvp.luau
```

Đặt thời gian chờ của lệnh là 10 phút. Nếu `test` hoặc `shot` bị ngắt giữa chừng, Studio còn ở Play: nhờ người dùng bấm Stop.

Mã trong `src/` là bản gốc, sửa xong phải `open` lại. Mỗi lần `open` tạo `build/<ten>-N.rbxl` mới. Bản cũ để mở chơi lại, và khi đóng thì lưu cả những gì đã sửa tay trong cửa sổ, nhưng phần đó không vào bản mới. Muốn quay lại mã cũ thì commit game bằng git mỗi khi một mốc được duyệt. Script này không bao giờ publish.

Thêm vào `tests/loop.luau` ít nhất ba khối của riêng game: động từ chính có tác dụng, thắng được bằng luật thật, thua được bằng luật thật.

**Qua mốc khi:** `test` đạt, và bạn đã xem ảnh chụp giữa ván. Rồi dừng cho người dùng chơi.

## Mốc 2 · Đã tay

- Bấm là thấy ngay trên máy người chơi, không đợi server. Nhận phím bấm sớm trong khoảng 0,2 giây.
- Mỗi lần trúng có đủ ba thứ: hình, tiếng, chuyển động của mục tiêu. Tiếng lên đỉnh đúng lúc trúng.
- Căng dần về cuối ván.
- Tìm cách phá game: khóa đối thủ mãi, chết không kịp phản ứng, đứng yên cũng thắng. Đặt trần cứng trong `Rules.luau`.

Hỏi người chơi đúng ba câu: Bạn hiểu phải làm gì sau bao lâu? Lúc nào thấy thích nhất? Có muốn chơi thêm ván nữa không? Câu thứ ba là "không" thì sửa vòng chơi, đừng thêm nội dung.

## Mốc 3 trở đi · Mỗi mốc một thứ

Làm trọn một thứ (luật, hình, tiếng, bot biết dùng, bài thử), rồi dừng cho người dùng chơi và duyệt. Phần đã duyệt thì giữ nguyên. Hình, HUD hoặc map tốn công thì đưa ảnh mẫu cho duyệt trước khi dựng.

### Mốc hình · Khi ván chơi đã vui

Làm theo phong cách đã chốt trong `BRIEF.md`. Đảo Tan đã đi trọn mốc này, luật chơi không đổi.

1. **Tách hình khỏi luật.** Server chỉ giữ khối va chạm vô hình và thuộc tính trạng thái. Client gắn mesh, hoạt ảnh và hiệu ứng theo các thuộc tính đó. Nhờ vậy `tests/loop.luau` vẫn dùng được sau khi thay toàn bộ hình.
2. **Lập danh sách mesh** trước khi dựng: tên, kích thước theo stud, điểm gốc, hướng trước, số tam giác tối đa. Nhân vật tách đầu, thân, chân để cử động. Phần đổi màu theo đội thì dựng bằng xám nhạt rồi nhân màu trong game.
3. **Ánh sáng trước, mesh sau.** Đặt bóng đổ, bầu trời, sương và màu nước, chụp một tấm khi vẫn còn khối đơn giản. Riêng bước này đã đổi hẳn cảm giác.
4. **Dựng mesh** bằng Blender nền, một tiến trình, `-t 2`. Xem ảnh dựng ở đúng góc máy trong game, sửa món yếu nhất trước. `mesh/pack.py` đóng gói, `mesh/Kit.luau` chép thành `src/client/Kit/init.luau` để nạp. Cần `pip install numpy zstandard` cho Python của Blender. Không có Blender thì ghép khối Part có vát và chăm ánh sáng.
5. **Mỗi trạng thái một dáng:** đứng, chạy, lấy đà, ra đòn, trúng đòn, thắng. Người chơi phải đọc được đòn sắp tới chỉ từ dáng.
   Cử động viết bằng lò xo (mục tiêu, độ cứng, độ lỏng) cho nén giãn, tai, khăn, chuông: trạng thái chỉ đặt mục tiêu, lò xo tạo quán tính. Đổi vận tốc đột ngột thì cộng phần chênh vào lò xo trượt của thân. Mẫu: `prototypes/dao-tan/src/client/Rams.luau`.
   Mesh nhân vật cần tách thêm: tai, đuôi khăn hai đoạn, và các lớp mắt (nhắm, đau, vui) đặt chồng lên mặt.
   Hình được phép chậm hơn luật: rơi khỏi đảo thì server tính ngay, còn hình khựng trên không 0,28 giây rồi mới rơi. Màn kết quả đợi hình rơi xong.
6. **Xem bốn khoảnh khắc:** vào ván, giao tranh, cuối ván, kết quả. Đóng Blender trước khi mở Studio.

### Mốc HUD, tiếng và cử động

- **HUD:** vẽ hai hướng khác hẳn nhau đè lên ảnh chụp thật, mỗi hướng ba cảnh (đang chơi, đếm ngược, kết quả). Lý do của từng hướng phải đến từ chính game. Người dùng chọn rồi mới dựng. Ghi số đo (tâm, cỡ, màu) ngay trong lúc vẽ để dựng không phải đoán. Ảnh nhỏ nạp bằng `EditableImage`, không cần tải lên Roblox, xem `prototypes/dao-tan/art/Pictures.py`.
- **Tiếng:** tìm bằng `search_asset` của Studio MCP, lọc tác giả `ProSoundEffects` và `APMOfficial`. Phát lần lượt trong Play, quay lại, đo điểm bắt đầu to, rồi nhờ người hoặc agent nghe được chọn. Mỗi tiếng ghi điểm bắt đầu, tốc độ, độ to, điểm cắt.
- **Phim trước, sửa sau:** quay bản hiện tại, cắt tờ ảnh phóng to vùng hành động (12 hình mỗi giây). Ảnh tĩnh không cho thấy hiệu ứng quay sai hướng, đứng đờ hoặc lệch nhịp.

## Khi nào dùng nhiều agent

Mốc 0 và 1 do một agent làm: chia nhỏ lúc này chỉ tạo ra nhiều bản luật trái nhau. Khi ván đầu đã chạy và người dùng cho phép dùng nhiều agent:

1. Viết tên thuộc tính, sự kiện và mốc thời gian vào `BRIEF.md`. Mỗi file chỉ một agent được ghi. Chỉ một agent điều khiển Studio.
2. Đề giao việc gồm: lời người dùng, file được sửa, thứ đã duyệt không được đụng, cách báo kết quả (đã thấy, đã đo hay chỉ đọc mã).
3. Một agent mới chỉ đọc mã và tìm lỗi. Mỗi lỗi có tình huống cụ thể, dòng mã và cách sửa nhỏ nhất. Nhắc họ soi: chết, rời trận, vào muộn, hết giờ đúng lúc ra đòn, client gửi bậy, mạng trễ.
4. Sửa xong, một agent mới khác soi riêng phần vừa sửa. Ở Bellwind lượt hai luôn tìm ra thêm lỗi: 11 rồi 4, 16 rồi 8, 7 rồi 1.

## Bẫy đã gặp

- `require` trong bài thử trả về bản module khác với bản đang chạy, nên không thấy trạng thái thật. Đọc và đặt thuộc tính thay cho gọi module.
- Bài thử trượt mà mã có vẻ đúng: nghi bài thử trước (bot đang đánh sẵn, mục tiêu tự hồi máu, cửa sổ mất tiêu điểm). Chạy lại một lần, vẫn trượt thì sửa.
- Hình cháy sáng hoặc mất bóng dù đã đặt `LightingStyle`: file Rojo thiếu `Technology: Future` nên Studio tự đổi về `Soft` và tăng `Brightness`. Mẫu đã có sẵn dòng này.
- `AutomaticSize` đo từ góc trên trái. Con nằm giữa khung (`AnchorPoint` 0.5) làm khung hẹp hơn chữ.
- Vật nằm ngay trước nhân vật dễ bị chính thân nhân vật che. Tính theo góc máy trước khi đặt.
- `shot` và `film` không chụp được `BillboardGui`. Đặt bảng tên trong `ScreenGui` bằng `WorldToViewportPoint` thì chụp được và co giãn theo màn hình.
- `TextSize` tính cả dòng, không phải cỡ chữ: Nunito cần nhân khoảng 1,33 so với cỡ chữ trong ảnh mẫu. Tối đa 100, chữ to hơn thì thêm `UIScale`.
- Tiếng phát lần đầu trễ khoảng 0,4 giây dù đã `PreloadAsync`. Lúc nạp, phát mỗi tiếng một lượt với `Volume = 0` rồi mới cho vào ván.
- Roblox hủy nhân vật của người rời đi trước khi `PlayerRemoving` kịp giữ lại. Dựng một thân thế chỗ và chép thuộc tính sang, để hàng trong bảng còn nguyên. Sau đó cho nó rơi hoặc giao cho bot, tùy luật game. Mẫu: `prototypes/dao-tan/src/server/Main.server.luau`.
- Bài một người không thấy lỗi vào giữa ván và rời giữa ván. Chạy `pvp` trước khi bàn giao, mẫu kịch bản: `prototypes/dao-tan/tests/pvp.luau`.
- `EditableMesh` trong `ViewportFrame` có phiên trống hẳn mà không báo lỗi. Chân dung tĩnh thì kết xuất sẵn thành ảnh từ dữ liệu mesh, mẫu: `prototypes/dao-tan/art/Portrait.py`.
- Trước khi bàn giao, quay một ván không dàn dựng (mẫu: `prototypes/dao-tan/tests/film-round.luau`). Dòng `-- @Cut` ngắt phim thành nhiều file, vì Studio ngừng ghi ở giây 30.
- Chụp từng tấm bằng `shot` vào lúc cần xem. Đừng viết vòng lặp chụp và bấm phím liên tục: tốn máy, và một tấm giữa ván thường đã đủ.
- Cửa sổ Studio phải hiện trên màn hình. Thu nhỏ thì ảnh đen và RAM tăng dần.
- Trước khi kết luận về FPS, đo thêm lúc đứng yên trong cùng lượt Play.
- Một máy không cho thấy lỗi mạng trễ. Game có PvP thì thử hai client bằng `StudioTestService` và đặt `IncomingReplicationLag` trước khi nói là PvP chạy được.

## Bàn giao

Nói theo thứ tự: mở file nào và bấm phím gì, đã thử gì, **chưa thử gì**, giả định nào cần người dùng xác nhận, và một câu hỏi cho mốc kế tiếp.
