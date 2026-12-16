# texture_check.py — usage / 使用说明

A first runnable piece for AI Pet Creator: it verifies the texture rules that
can be checked from the image alone before upload.

AI Pet Creator 的第一个可运行小工具：上传前先检查仅凭图片本身就能验证的贴图规则。

## Run / 运行

```bash
pip install Pillow
python texture_check.py your_texture_1024.png
python texture_check.py your_texture_1024.png --json
```

## Checks / 检查项

- PNG format / PNG 格式
- Exactly 1024 × 1024 / 尺寸严格 1024 × 1024
- Pure-black corners / 四角纯黑
- No fully transparent pixels / 无全透明像素
- Black background present outside the UV islands / UV 岛外有黑底
- Prints dominant colours for expression-colour notes / 输出主色，方便记录表情色

UV-region placement and front/back seam continuity need the template mesh and
are not claimed here. / UV 分区位置和前后接缝需要模板模型才能验，这里不冒充已检查。

## Verified example / 实测

- `cream_lamb_texture_v4_1024.png` — all checks PASS, black background 29.2%.
- A 2560 × 640 preview image — correctly FAILs size, corners and background.
