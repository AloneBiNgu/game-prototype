# game-prototype

[English](README.md)

Skill cho Claude Code: biến một câu ý tưởng thành prototype Roblox chơi được trọn một ván với bot, rồi nâng cấp từng mốc. Dùng cho Windows và macOS.

## Cài

**1. Skill** (cùng một lệnh cho PowerShell và Terminal của macOS)

```
git clone https://github.com/AloneBiNgu/game-prototype "$HOME/.claude/skills/game-prototype"
```

**2. Công cụ**

- [Roblox Studio](https://create.roblox.com). Mở lên, đăng nhập, rồi bật máy chủ MCP: Assistant, phần cài đặt, MCP Servers.
- [uv](https://docs.astral.sh/uv/getting-started/installation/), tự mang theo Python.
- [Rokit](https://github.com/rojo-rbx/rokit), rồi chạy:

```
rokit add --global rojo-rbx/rojo
rokit add --global lune-org/lune
```

**3. Kiểm tra.** Mở Studio rồi chạy lệnh này, nó liệt kê thứ còn thiếu và cách sửa:

```
uv run "$HOME/.claude/skills/game-prototype/scripts/studio.py" check
```

## Dùng

Mở Claude Code trong thư mục bất kỳ rồi gõ ý tưởng bằng tiếng Việt:

```
/game-prototype cừu húc nhau trên hòn đảo đang tan dần
```

Claude viết bản tóm tắt cho bạn sửa một lần, dựng ván đầu bằng khối đơn giản, tự thử trong Studio, rồi dừng cho bạn chơi trước khi làm tiếp.

## Chạy được ở đâu

| | Tình trạng |
|---|---|
| Windows | Đã dùng để làm trọn một game, mới trên một máy |
| macOS | Đã đối chiếu đường dẫn với gói Studio cho Mac. **Chưa chơi thử trên máy Mac thật**, rất mong được báo lỗi |
| Linux | Không. Roblox Studio không có bản Linux |

Mới được thử với một game đấu trường theo ván. Thể loại khác cần tự thiết kế vòng ván và `tests/loop.luau`.

Blender là tùy chọn, dùng khi muốn mesh riêng. Khi đó Python của Blender cần `numpy` và `zstandard`.

## Giấy phép

[MIT](LICENSE)
