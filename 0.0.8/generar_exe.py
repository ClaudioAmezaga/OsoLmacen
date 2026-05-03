import os

# Nombre del archivo principal de tu juego
archivo_principal = "ui_principal.py"

# Si quieres añadir recursos externos, añade aquí rutas:
# ejemplo: "--add-data \"imagenes;imagenes\" "
recursos = ""

comando = (
    f'pyinstaller --onefile --windowed {recursos} {archivo_principal}'
)

print("Ejecutando:", comando)
os.system(comando)
print("\n✔ PROCESO COMPLETADO")
print("Tu ejecutable está en la carpeta: dist/")
