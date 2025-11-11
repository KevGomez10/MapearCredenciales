# MapearCredencialesSMB

**Proyecto:** Scripts para autenticar (guardar credenciales) en hosts Windows vía SMB sin mapear unidades fijas.

**Resumen**
Este pequeño proyecto contiene scripts en Python que automatizan la autenticación hacia múltiples equipos Windows usando `net use` (recurso `IPC$`) o `cmdkey` (Credential Manager). El objetivo es **establecer sesiones autenticadas** o **guardar credenciales** para hosts remotos sin montar carpetas específicas ni asignar letras de unidad.

> ⚠️ *Importante:* Nunca incluyas direcciones IP, usuarios o contraseñas reales en el repositorio. Usa plantillas y variables de entorno o archivos `hosts.csv` con ejemplos.

---

## Características

* Autentica contra múltiples IPs usando `IPC$` (no monta carpetas).
* Permite credenciales por defecto y sobrescribir por IP (mapeo de overrides).
* Opcional: eliminar conexiones previas para evitar errores de credenciales (1219).
* Output legible y resumen final de resultados.
* Plantilla para leer desde `hosts.csv` si prefieres manejar entradas fuera del script.

---

## Estructura del repositorio (sugerida)

```
MapearCredencialesSMB/
├─ scripts/
│  ├─ mapear_varias_ips.py          # script principal (IPC$ por defecto)
│  ├─ mapear_varias_ips_overrides.py# usa diccionario overrides en el script
│  ├─ mapear_desde_csv.py           # lee hosts.csv
│  └─ save_creds_cmdkey.py         # guarda credenciales con cmdkey
├─ examples/
│  └─ hosts_template.csv
├─ docs/
│  └─ README - MapearCredencialesSMB.md
├─ .gitignore
└─ LICENSE
```

---

## Requisitos

* Windows (cliente) con `net` y `cmdkey` disponibles (herramientas integradas en Windows).
* Python 3.6+ instalado.
* Privilegios de usuario adecuados según los hosts remotos (algunas acciones requieren permisos administrativos en el host remoto).

---

## Instalación rápida

1. Clona el repositorio en tu máquina Windows:

   ```bash
   git clone https://github.com/tu_usuario/MapearCredencialesSMB.git
   cd MapearCredencialesSMB
   ```
2. (Opcional) Crea un entorno virtual y activa:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
3. Ejecuta el script principal con Python:

   ```bash
   python scripts\mapear_varias_ips.py
   ```

---

## Uso

### 1) Uso básico con `IPC$` (autenticación de sesión)

Edita `scripts/mapear_varias_ips.py` y reemplaza la lista de `ips` por tus hosts (en el archivo **no** pongas credenciales reales si el repo será público). Por defecto el script usa `monitor/monitor`.

Ejecuta:

```bash
python scripts\mapear_varias_ips.py
```

Se mostrará por cada IP si la autenticación fue `OK` o `ERROR` con el código de retorno y mensajes de `net`.

### 2) Credenciales por IP (overrides)

En `mapear_varias_ips_overrides.py` puedes definir un diccionario `overrides = {"IP": ("user", "pass", "share")}` para que ciertas IPs usen credenciales distintas.

### 3) Leer desde `hosts.csv`

Ejemplo de `examples/hosts_template.csv`:

```
ip,username,password,share
192.168.1.131,monitor,monitor,IPC$
192.168.1.85,root,T3cn0l0g14,IPC$
```

Usa `mapear_desde_csv.py` para procesar el CSV. Ventaja: editar datos sin tocar código.

### 4) Guardar credenciales con `cmdkey` (recomendado para Credential Manager)

`save_creds_cmdkey.py` usa `cmdkey /add:<target> /user:<user> /pass:<pass>` para guardar las credenciales en el Administrador de credenciales de Windows. Windows utilizará esas credenciales cuando accedas a recursos del host.

Borrar una credencial:

```cmd
cmdkey /delete:192.168.1.131
```

---

## Ejemplos (sin datos reales)

**mapear_varias_ips.py (fragmento)**

```python
ips = [
  "IP_DEL_HOST_1",
  "IP_DEL_HOST_2",
]
username = "monitor"
password = "<PASSWORD-DE-EJEMPLO>"
share_name = "IPC$"
```

**hosts_template.csv**

```
ip,username,password,share
HOST_IP_1,monitor,monitor,IPC$
HOST_IP_2,user2,secret123,IPC$
```

---

## Buenas prácticas y seguridad

* **Nunca** subas credenciales reales a GitHub.
* Usa variables de entorno o pide la contraseña en tiempo de ejecución con `getpass.getpass()` si vas a ejecutar en máquinas compartidas.
* Considera usar `cmdkey` para almacenar en Credential Manager en lugar de mantener contraseñas en archivos.
* Asegúrate de que el tráfico SMB esté en una red segura (no usar en redes públicas sin túneles/VPN).
* Documenta claramente qué hosts usan credenciales diferentes (fuera del repo, p.ej. en un vault privado).

---

## Manejo de errores comunes

* **Error 86 (contraseña inválida):** credencial incorrecta; prueba manualmente con `net use`.
* **Error 1219 (conflicto de credenciales):** hay otra sesión abierta hacia el mismo host con otras credenciales. Solución: `net use * /delete` (desconecta todas las unidades) o eliminar la conexión específica antes de crear la nueva.
* **Error 67 (nombre de red no encontrado):** estás intentando conectar a un recurso compartido que no existe; usa `IPC$` si tu intención es solo autenticar.

---

## Pruebas y verificación

* Ver conexiones activas:

  ```cmd
  net use
  ```

  Deberías ver entradas como `\\<IP>\IPC$` si la autenticación fue exitosa.

* Listar credenciales guardadas (`cmdkey`):

  ```cmd
  cmdkey /list
  ```

---

## Contribuciones

* Si quieres mejorar el proyecto, crea un *fork* y abre *pull requests*.
* Buenas ideas: soporte para autenticación por dominio, integración con Windows Credential Manager (API en lugar de `cmdkey`), tests unitarios, logging a archivo y manejo paralelo (ThreadPoolExecutor) para acelerar procesos.

---

## Licencia

Este proyecto se publica bajo la licencia **MIT**. (Incluye `LICENSE` con el texto apropiado.)

---

## Contacto

Si quieres que te prepare otros archivos para el repo (LICENSE, CONTRIBUTING, ISSUE_TEMPLATE, scripts adicionales o traducción al inglés), dímelo y los creo listo para subir.

> ¡Listo! Si quieres, genero también el archivo `hosts_template.csv`, `.gitignore` y `LICENSE` (MIT) para que lo descargues y subas al repo.
