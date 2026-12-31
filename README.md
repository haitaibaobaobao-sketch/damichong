# 大米虫 · 桌面宠物

> 2027 新年第一抽象

一只会在 Windows 桌面上乱爬的大米虫（米象）。
透明置顶、鼠标靠近就逃、点它一下会被吓飞、还会慢慢长大。

![preview](preview.gif)

## 玩法

- 它会自己满桌面乱爬（走走停停、忽快忽慢、动不动猛拐弯）
- 鼠标变成苍蝇拍（系统箭头、输入框光标、手型全换成拍子）
- 鼠标一靠近（170 像素内）它就掉头狂逃
- 点它一下 → 吓到，加速逃跑
- 按住左键可以拎着它拖来拖去
- 右键它 → 暂停 / 继续、退出（退出后鼠标恢复正常）
- 活久了会慢慢长大（最大 1.9 倍）

## 运行

Windows + Python 3（用自带的 tkinter，不用装第三方库）

```
python rice_bug.py
```

或者双击 `大米虫子.bat`。

> `swatter.cur` 要和 `rice_bug.py` 放在同一个文件夹（苍蝇拍鼠标指针就是这个文件）。

## 文件

| 文件 | 说明 |
|---|---|
| `rice_bug.py` | 主程序（纯 Python 标准库） |
| `swatter.cur` | 苍蝇拍鼠标指针（80×80） |
| `大米虫子.bat` | 一键启动 |
| `preview.gif` | 演示动图 |

## 原理

- 窗口用 `overrideredirect` + `-transparentcolor` 做成透明置顶、只有画出来的虫子那部分能被看到/点到；
- 虫子的身体、腿、触角都是在 tkinter Canvas 上实时矢量画的，没有用图片素材；
- 苍蝇拍光标是用 Win32 的 `LoadCursorFromFileW` + `SetSystemCursor` 替换系统光标，退出时用 `SystemParametersInfoW(SPI_SETCURSORS)` 恢复原样。
