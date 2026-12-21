# game-prototype

Skill cho Claude Code: biến một câu ý tưởng thành prototype Roblox chơi được trọn một ván với bot, rồi nâng cấp từng mốc.

## Cài

```
git clone https://github.com/AloneBiNgu/game-prototype "$HOME/.claude/skills/game-prototype"
```

Cần có:

- Windows, Roblox Studio đã đăng nhập và bật máy chủ MCP (trong phần cài đặt của Assistant).
- Python 3.11 trở lên, `pip install "mcp<2"`.
- `rokit add --global rojo-rbx/rojo` và `rokit add --global lune-org/lune`.
- Làm mesh thì thêm Blender, với `numpy` và `zstandard` trong Python của Blender.

## Dùng

Mở Claude Code trong thư mục dự án rồi gõ, ví dụ:

```
/game-prototype cừu húc nhau trên hòn đảo đang tan dần
```

Claude viết bản tóm tắt cho bạn sửa một lần, dựng ván đầu bằng khối đơn giản, tự thử trong Studio, rồi dừng cho bạn chơi trước khi làm tiếp.

## Bên trong

| File | Việc |
|---|---|
| `SKILL.md` | Quy trình từng mốc và các bẫy đã gặp |
| `scripts/studio.py` | Dựng, thử, chụp, quay phim, thử hai người chơi trong Studio. Không bao giờ publish |
| `template/` | Khung dự án Rojo và bài thử vòng ván |
| `mesh/` | Đưa mesh từ Blender vào game mà không cần tải lên Roblox |

Mới được thử với một game đấu trường theo ván. Thể loại khác thì cần tự thiết kế lại vòng ván và `tests/loop.luau`.

## Giấy phép

[MIT](LICENSE)
