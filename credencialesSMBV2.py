import subprocess

# Lista principal de IPs
ips = [
    "la ip a la que te quieres conectar (192.168.1.xx)",
    "la ip a la que te quieres conectar (192.168.1.xx)",
    "la ip a la que te quieres conectar (192.168.1.xx)",
    "la ip a la que te quieres conectar (192.168.1.xx)",
    "la ip a la que te quieres conectar (192.168.1.xx)"
    # añade más si hace falta
]

# Credenciales por defecto
default_username = "monitor"
default_password = "monitor"
default_share = "IPC$"  # autenticación de sesión (no carpeta)

# Diccionario con overrides por IP: ip -> (username, password, share)
overrides = {
    # Ejemplo: IP con credenciales diferentes
    "192.168.1.85": ("root", "T3cn0l0g14", "IPC$"),
    "192.168.1.139": ("otrouser", "otracontra", "IPC$"),
    # añade más overrides según necesites
}

results = []

for ip in ips:
    # selecciona credenciales: override si existe, otherwise default
    if ip in overrides:
        username, password, share_name = overrides[ip]
    else:
        username, password, share_name = default_username, default_password, default_share

    resource = f"\\\\{ip}\\{share_name}"

    # Eliminamos una conexión previa a ese recurso (evitar 1219/conflictos)
    subprocess.run(["net", "use", resource, "/delete"], capture_output=True, text=True)

    # Construimos y ejecutamos
    cmd = ["net", "use", resource, password, f"/user:{username}", "/persistent:yes"]
    print(f"\nEjecutando: net use {resource} /user:{username} /persistent:yes ...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    rc = res.returncode

    if rc == 0:
        print(f"[OK] {ip} (user: {username})")
        results.append((ip, "OK", username))
    else:
        stdout = res.stdout.strip()
        stderr = res.stderr.strip()
        print(f"[ERROR] {ip} -> rc={rc}")
        if stdout:
            print("STDOUT:", stdout)
        if stderr:
            print("STDERR:", stderr)
        results.append((ip, f"ERROR rc={rc}", stdout + "\n" + stderr))

# Informe final
print("\n--- Resumen ---")
for ip, status, info in results:
    print(f"{ip}: {status} ({info})")

input("\nPresiona Enter para finalizar...")
