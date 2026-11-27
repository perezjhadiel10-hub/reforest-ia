REFOREST-IA - PUBLICACION EN RENDER

Archivos:
- reforest_ia.py: aplicacion web Python.
- requirements.txt: no requiere paquetes externos.
- render.yaml: configuracion automatica para Render.

PUBLICAR:
1. Crea una cuenta en https://github.com/ e inicia sesion.
2. Pulsa New repository, ponle reforest-ia y elige Public.
3. Sube estos tres archivos a la raiz del repositorio (Add file > Upload files).
4. Abre https://render.com/ e inicia sesion (puedes usar GitHub).
5. En Render: New + > Web Service.
6. Conecta el repositorio reforest-ia.
7. Si Render detecta render.yaml, revisa la configuracion. Si no, configura:
   Runtime: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: python reforest_ia.py
   Plan: Free
8. Pulsa Create Web Service y espera a que termine el deploy.
9. Abre la URL https://NOMBRE.onrender.com que Render muestre arriba.

NOTAS:
- No hay sensores reales: las lecturas y alertas son inventadas.
- El servicio gratuito puede tardar en despertar si lleva un tiempo sin visitas.
- El historial esta en memoria y puede reiniciarse cuando Render reinicie la app.
