# Generador de Iconos con Fondo Transparente - Kie AI + rembg

Skill para generar iconos/objetos con fondo transparente, listos para usar como overlay en video. Genera via Kie AI (Nano Banana Pro) con fondo solido y automaticamente remueve el fondo con rembg.

## Uso

```
/icon-gen [tema/descripcion]
/icon-gen [tema] --count 8
/icon-gen [tema] --colors "green,blue,purple"
/icon-gen [tema] --bundle [bundle_id]
/icon-gen [tema] --output [carpeta]
/icon-gen [tema] --no-rembg           # Solo genera, no quita fondo
/icon-gen [tema] --keep-originals     # Guarda version con fondo Y sin fondo
```

**Parametros:**
- `tema/descripcion`: Tema del video o lista de iconos necesarios
- `--count N`: Cantidad de iconos (default: 6)
- `--colors "c1,c2,c3"`: Colores de fondo solido para generacion (default: variados)
- `--bundle [id]`: Guardar en carpeta de bundle existente
- `--output [path]`: Carpeta de salida personalizada
- `--style [style]`: Estilo visual: watercolor (default), flat, sketch
- `--no-rembg`: Desactivar remocion de fondo (solo genera con fondo solido)
- `--keep-originals`: Guardar ambas versiones (con fondo y sin fondo)
- `--force`: Regenerar todos (borra existentes)

## Flujo Automatico

```
1. Analiza tema → genera lista de iconos
2. Crea prompts con fondo solido de color
3. Genera imagenes via Kie AI (paralelo)
4. Remueve fondo automaticamente con rembg
5. Guarda PNGs transparentes listos para overlay
```

El output final son **PNGs con fondo transparente**. No necesitas hacer chroma key manualmente.

## Estilos Disponibles

### watercolor (default)
- Lapices de colores + acuarela
- Trazos organicos e imperfectos (charming)

### flat
- Ilustracion plana sin texturas
- Bordes limpios y definidos

### sketch
- Estilo boceto a tinta negra
- Lineas finas con relleno suave de color

## Reglas de Generacion

### Formato
- **SIEMPRE 1:1** (cuadrado)
- Resolucion: 2K
- Output: PNG con transparencia (RGBA)

### Fondo para generacion
Se usa fondo solido para que Kie AI genere el objeto limpio. rembg lo remueve despues.
Colores por defecto (se rotan):
- Verde: `#22c55e`
- Azul: `#3b82f6`
- Morado: `#8b5cf6`
- Naranja: `#f97316`
- Teal: `#14b8a6`
- Cyan: `#06b6d4`
- Rosa: `#ec4899`
- Amarillo: `#eab308`

### Objeto/Icono
- **Centrado** en el frame
- Ocupa **65-75% del area**
- **SIN texto** en la imagen
- **UN solo objeto** por imagen
- Estilo hand-drawn por default

### Prompt Template
```
Single clean icon illustration on solid [COLOR] background ([HEX]).
A hand-drawn [DESCRIPCION DEL OBJETO].
Colored pencil and watercolor style, [COLORES DEL OBJETO].
Centered composition, large object filling 70% of frame.
No text. Clean solid background for easy background removal.
```

## Output

Por defecto solo guarda la version sin fondo:
```
[output_dir]/
├── icon-01-[nombre].png          # Fondo transparente (RGBA)
├── icon-02-[nombre].png
├── ...
└── manifest.json
```

Con `--keep-originals`:
```
[output_dir]/
├── icon-01-[nombre].png          # Fondo transparente
├── icon-01-[nombre]-original.png # Con fondo solido
├── ...
└── manifest.json
```

## Script

El skill ejecuta `scripts/generate-icons.py`. Uso directo:

```bash
python3 scripts/generate-icons.py [output_dir] [icons.json]
python3 scripts/generate-icons.py [output_dir] [icons.json] --no-rembg
python3 scripts/generate-icons.py [output_dir] [icons.json] --keep-originals
```

El JSON de entrada tiene este formato:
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

## Dependencias

```bash
pip install rembg Pillow requests
```

- `rembg`: Remocion de fondo con modelo U2-Net (se descarga automaticamente la primera vez, ~170MB)
- `Pillow`: Manipulacion de imagenes
- `requests`: API calls a Kie AI

## Paleta de Fondos

| Categoria | Color | Hex | Uso tipico |
|-----------|-------|-----|-----------|
| Exito/Go | Verde | #22c55e | Checkmarks, deploy |
| Tech/Code | Azul | #3b82f6 | Monitores, APIs |
| Premium | Morado | #8b5cf6 | Documentos, guias |
| Energia | Naranja | #f97316 | Herramientas |
| Flow | Teal | #14b8a6 | Automatizacion |
| Info | Cyan | #06b6d4 | Play buttons |
| Alerta | Rosa | #ec4899 | Alertas |
| Atencion | Amarillo | #eab308 | Ideas, tips |

## Costos

- Kie AI: ~$0.09-0.12 por imagen
- 6 iconos: ~$0.54-0.72
- rembg: gratis (local, no API)

## Troubleshooting

**"ModuleNotFoundError: No module named 'rembg'"**
→ `pip3 install rembg`

**"El fondo no se quita bien"**
→ Usar `--keep-originals` para revisar la imagen original. Si el fondo no es suficientemente uniforme, ajustar el prompt para hacerlo mas limpio.

**"Primera ejecucion muy lenta"**
→ Normal. rembg descarga el modelo U2-Net (~170MB) la primera vez. Despues es rapido.

**"El objeto sale cortado"**
→ Verificar que el prompt dice "centered composition, large object filling 70% of frame"

**"Timeout de Kie AI"**
→ Reintentar. El script hace polling automatico por hasta 4 minutos.
