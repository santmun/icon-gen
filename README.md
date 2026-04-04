# icon-gen

Genera iconos con fondo transparente usando Kie AI (Nano Banana Pro) + rembg.

Genera objetos/iconos aislados via IA, les quita el fondo automaticamente, y entrega PNGs con transparencia listos para usar como overlay en video.

## Flujo

```
Prompt → Kie AI genera icono con fondo solido → rembg remueve fondo → PNG transparente
```

## Instalacion

```bash
pip install rembg Pillow requests
```

## Uso

```bash
# Generar iconos desde archivo JSON
python3 generate-icons.py <output_dir> <icons.json>

# Sin remover fondo
python3 generate-icons.py <output_dir> <icons.json> --no-rembg

# Guardar ambas versiones (con y sin fondo)
python3 generate-icons.py <output_dir> <icons.json> --keep-originals

# Controlar paralelismo
python3 generate-icons.py <output_dir> <icons.json> --concurrency 6
```

## Formato del JSON

```json
[
  {
    "id": 1,
    "filename": "icon-01-guia.png",
    "bg_color": "#8b5cf6",
    "prompt": "Single clean icon illustration on solid purple background (#8b5cf6). A hand-drawn open guidebook with tabbed pages and a bookmark ribbon. Colored pencil and watercolor style, white and cream tones. Centered composition, large object filling 70% of frame. No text. Clean solid background for easy background removal."
  }
]
```

## API Key

Configura tu API key de Kie AI:

```bash
export KIE_AI_API_KEY="tu-api-key"
```

O edita directamente en el script.

## Output

```
output_dir/
├── icon-01-guia.png          # PNG con fondo transparente (RGBA)
├── icon-02-deploy.png
├── ...
└── manifest.json             # Metadata de generacion
```

## Como funciona

1. Envia prompts a Kie AI (Nano Banana Pro) en paralelo
2. Cada imagen se genera con un fondo solido de un solo color
3. rembg (modelo U2-Net) remueve el fondo automaticamente
4. El resultado es un PNG con canal alpha (transparente)

## Dependencias

- **rembg**: Remocion de fondo con U2-Net (primera ejecucion descarga modelo ~170MB)
- **Pillow**: Manipulacion de imagenes
- **requests**: Llamadas a la API de Kie AI

## Costo

~$0.09-0.12 por icono (Kie AI). rembg es gratis (corre local).
