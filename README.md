# Polla Bucaramanga vs Santa Fe — Streamlit

Aplicación sencilla para pronosticar la final y ver un ranking que se actualiza durante el partido.

## Incluye
- Nombre/apodo de participante (único; permite actualizar el pronóstico antes del cierre).
- Campeón, marcador exacto y goleador en desplegable.
- Puntaje: campeón 2, resultado (ganador/empate) 2, marcador exacto 5, goleador 1. Máximo 10.
- Panel administrador para ingresar marcador en vivo, goleador(es) confirmado(s), campeón y cierre de la polla.
- Ranking se refresca automáticamente cada 30 segundos.
- SQLite para guardar participantes y estado del partido.

## Ejecutar en Windows (CMD)
1. Instala Python 3.10 o superior.
2. Abre CMD en esta carpeta.
3. Ejecuta:

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set POLLA_ADMIN_PASSWORD=tu_clave_segura
streamlit run app.py
```

Se abrirá la aplicación en el navegador. Para compartirla, despliega el proyecto en Streamlit Community Cloud o en un servidor accesible.

## Despliegue en Streamlit Community Cloud
- Sube `app.py`, `requirements.txt` y este README a un repositorio GitHub.
- En Streamlit Cloud crea la app apuntando a `app.py`.
- En **Settings > Secrets** agrega:

```toml
POLLA_ADMIN_PASSWORD = "tu_clave_segura"
```

Nota: SQLite en un hosting con almacenamiento efímero puede perder datos al reiniciar o redeploy. Para una polla pública importante, usa un servicio persistente (por ejemplo Supabase/Postgres) o un servidor con disco persistente.

## Jugadores
La lista está basada en convocados y planteles publicados para la final de diciembre de 2026. Revisa y ajusta los nombres en las listas `BUCARAMANGA` y `SANTA_FE` al inicio de `app.py` si hay cambios o quieres incluir suplentes adicionales. La lista del desplegable incluye todos los nombres de ambas listas.

## Reglas del ranking
- Campeón: 2 puntos si el equipo elegido coincide con el campeón oficial (se asigna al definir la final).
- Resultado: 2 puntos si el pronóstico de ganador/empate coincide con el marcador que ingrese el administrador.
- Marcador exacto: 5 puntos si ambos goles coinciden con el marcador ingresado.
- Goleador: 1 punto si coincide con el goleador seleccionado en administración.
- Durante el juego, Resultado y Marcador son provisionales según el marcador en vivo.
- Si hay varios goleadores, el administrador puede registrar uno por actualización; el campo está pensado para el goleador individual de la polla. Para adaptar el cálculo a múltiples goleadores, puede cambiarse a una selección múltiple.
