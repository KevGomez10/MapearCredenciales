# libreria para ejecutar comandos del sistema
import subprocess

# Lista de IPs a las que quieres "autenticar" (añade las que necesites)
ips = [ #lo almacenamos en una lista para poder iterar
    "la ip a la que te quieres conectar (192.168.1.xx)",
    "la ip a la que te quieres conectar (192.168.1.xx)",
    "la ip a la que te quieres conectar (192.168.1.xx)",
    "la ip a la que te quieres conectar (192.168.1.xx)",
    "la ip a la que te quieres conectar (192.168.1.xx)"
    
]


username = "monitor"
password = "monitor"
share_name = "IPC$"  # hace que se conecte al pc directamente sin necesidad de un recurso compartido específico

results = []

for ip in ips:
    resource = f"\\\\{ip}\\{share_name}"

    # Intentamos borrar una conexión previa hacia ese recurso (evita errores 1219/conflictos)
    subprocess.run(["net", "use", resource, "/delete"], capture_output=True, text=True)

    # Construimos el comando (pasamos la contraseña explícita como segundo argumento)
    cmd = ["net", "use", resource, password, f"/user:{username}", "/persistent:yes"]

    # Por seguridad no mostramos la contraseña en el log, imprimimos sólo recurso y usuario
    print(f"\nEjecutando: net use {resource} /user:{username} /persistent:yes ...")

    res = subprocess.run(cmd, capture_output=True, text=True)
    rc = res.returncode

    if rc == 0:
        print(f"[OK] {ip}")
        results.append((ip, "OK", res.stdout.strip() or res.stderr.strip()))
    else:
        # mostramos mensajes útiles para depurar
        stdout = res.stdout.strip()
        stderr = res.stderr.strip()
        print(f"[ERROR] {ip} -> rc={rc}")
        if stdout:
            print("STDOUT:", stdout)
        if stderr:
            print("STDERR:", stderr)
        results.append((ip, f"ERROR rc={rc}", (stdout + "\n" + stderr).strip()))

# Informe final sencillo
print("\n--- Resumen ---")
for ip, status, msg in results:
    print(f"{ip}: {status}")

input("\nPresiona Enter para finalizar...")