Aplicación de escritorio para ocultar texto cifrado dentro de archivos PDF y DOCX, y para leerlo después desde la misma interfaz. Está hecha en Python con CustomTkinter.

## Características

- Oculta texto en archivos PDF y DOCX sin alterar su contenido visible.
- Lee el texto oculto y lo muestra en el mismo recuadro de edición.
- Cifra el texto con AES-256-GCM antes de incrustarlo. La clave se deriva de una contraseña con scrypt.
- No modifica el archivo original: guarda el resultado como `nombre_stego.ext` en la misma carpeta, sin sobrescribir archivos existentes.
- Ejecuta las operaciones en un hilo aparte para que la ventana no se congele.
- Los logs nunca registran el texto ni la contraseña.

## Requisitos

- Python 3.10 o superior
- Tkinter (incluido en la mayoría de instalaciones de Python; en algunas distribuciones de Linux se instala aparte, por ejemplo `python3-tk`)

## Instalación

```bash
git clone <url-del-repositorio>
cd stegano_app

python -m venv .venv
source .venv/bin/activate      # Linux y macOS
.venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

1. Pulsa "Seleccionar archivo" y elige un PDF o DOCX.
2. Escribe la contraseña (entre 8 y 256 caracteres).
3. Para ocultar texto: escríbelo en el recuadro y pulsa "Ocultar texto". Se crea un archivo nuevo con el sufijo `_stego`.
4. Para leer texto: selecciona el archivo, escribe la misma contraseña y pulsa "Leer texto oculto". El contenido aparece en el recuadro.
5. "Limpiar" borra la contraseña y el texto de la pantalla.

Si la contraseña es incorrecta o los datos fueron alterados, la aplicación muestra un error de descifrado sin indicar cuál fue la causa.

## Límites

| Parámetro | Valor |
|---|---|
| Tamaño máximo de archivo | 20 MB |
| Longitud máxima del texto | 10 000 caracteres |
| Longitud de contraseña | 8 a 256 caracteres |
| Formatos soportados | `.pdf`, `.docx` |

Los valores se ajustan en `config.py`.

## Estructura del proyecto

```
stegano_app/
├── main.py              punto de entrada
├── config.py            constantes globales
├── requirements.txt
├── core/
│   ├── exceptions.py    excepciones propias
│   ├── models.py        resultados de lectura y escritura
│   └── service.py       orquesta validación, cifrado y handlers
├── handlers/
│   ├── base.py          clase abstracta y utilidades comunes
│   ├── registry.py      asocia extensiones con handlers
│   ├── pdf_handler.py   datos ocultos en metadatos del PDF
│   └── docx_handler.py  datos ocultos en una parte customXml
├── gui/
│   ├── app.py           ventana principal
│   ├── main_view.py     vista y flujo de la interfaz
│   └── widgets.py       componentes reutilizables
└── utils/
    ├── crypto.py        cifrado y descifrado
    ├── validators.py    validación de rutas, texto y contraseña
    └── logger.py        configuración de logs
```

Las dependencias van en una sola dirección: `gui` usa `core`, y `core` usa `handlers` y `utils`. La interfaz nunca habla con los handlers directamente.

## Cómo funciona

1. El servicio valida el archivo, el texto y la contraseña.
2. El texto se cifra con AES-256-GCM. El resultado lleva una versión, una sal y un nonce aleatorios.
3. El bloque cifrado se antepone con una firma (`STGN1`) para identificar archivos que ya contienen datos.
4. El handler del formato incrusta el bloque codificado en base64:
   - PDF: campo de metadatos `/StganoData`.
   - DOCX: parte `customXml` registrada en el paquete.
5. El archivo se escribe primero en un temporal y luego se mueve al destino final.

## Seguridad

- El cifrado autentica los datos: cualquier modificación se detecta al descifrar.
- El XML del DOCX se procesa con entidades externas y acceso a red desactivados.
- Los errores inesperados se registran en `logs/app.log` y al usuario solo se le muestra un mensaje genérico.
- Las rutas se resuelven y se validan antes de abrirse, y se rechazan archivos vacíos, demasiado grandes o de formato no permitido.

## Limitaciones

- Esto es ocultación con cifrado, no invisibilidad, quien inspeccione los metadatos del PDF o la estructura del DOCX verá que existe un bloque de datos, aunque no podrá leerlo sin la contraseña.
- Si otro programa reescribe el archivo (imprimir a PDF, guardar con herramientas que descartan partes desconocidas), el texto oculto puede perderse.
- Los PDF protegidos con contraseña no se admiten.
- No existe recuperación de contraseña: si se pierde, el texto no se puede descifrar.
