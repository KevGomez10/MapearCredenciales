"""
mapear_template.py

Plantilla segura para Mapear/Autenticar contra múltiples hosts Windows vía SMB.
- No incluye credenciales reales.
- Usa hosts.csv (si existe) con columnas: ip,username,password,share
- Si no quieres poner contraseñas en claro, el script pedirá una contraseña por defecto
  (se puede dejar el campo password vacío en el CSV para que use la contraseña por defecto).
- Soporta dos modos:
    1) net use IPC$ (crea una sesión autenticada sin montar una unidad)
    2) cmdkey (opcional) para guardar credenciales en el Credential Manager de Windows

USO SUGERIDO:
1) Copia este archivo y el archivo `hosts_template.csv` al repo (EDITA hosts_template.csv con tus hosts de prueba, sin datos reales si el repo será público).
2) Ejecuta `python mapear_template.py` en Windows.

IMPORTANTE: evita subir credenciales reales a repositorios públicos. Usa variables de entorno, vaults o archivos privados si es necesario.
"""

import csv
import subprocess
from pathlib import Path
import getpass
import argparse
import sys
from typing import List, Dict, Tuple

HOSTS_CSV = Path("hosts.csv")  # plantilla: examples/hosts_template.csv
RESULTS_CSV = Path("resultados.csv")


def read_hosts_from_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [ {k: (v or "").strip() for k, v in row.items()} for row in reader ]
    return rows


def save_results_csv(rows: List[Tuple[str,str,str]]):
    # rows: list of (ip, status, message)
    with RESULTS_CSV.open("w", newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["ip","status","message"])
        writer.writerows(rows)


def netuse_authenticate(ip: str, username: str, password: str, share: str = "IPC$") -> Tuple[int, str]:
    """Intenta autenticar con net use a resource \\ip\share usando username/password.
    Retorna (returncode, combined_output)
    """
    resource = f"\\\\{ip}\\{share}"

    # intentamos eliminar conexión previa al recurso para evitar conflictos
    subprocess.run(["net", "use", resource, "/delete"], capture_output=True, text=True)

    cmd = ["net", "use", resource, password, f"/user:{username}", "/persistent:yes"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    out = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
    return res.returncode, out


def cmdkey_store(ip: str, username: str, password: str) -> Tuple[int, str]:
    """Guarda credencial en Credential Manager con cmdkey. target = ip"""
    cmd = ["cmdkey", "/add:" + ip, "/user:" + username, "/pass:" + password]
    res = subprocess.run(cmd, capture_output=True, text=True)
    out = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
    return res.returncode, out


def main():
    parser = argparse.ArgumentParser(description="Plantilla para autenticar hosts SMB (IPC$) o guardar credenciales con cmdkey")
    parser.add_argument("--use-cmdkey", action="store_true", help="Guardar credenciales en Credential Manager (cmdkey) en lugar de usar net use")
    parser.add_argument("--ask-password", action="store_true", help="Pedir una contraseña por defecto (se usará cuando la fila del CSV tenga password vacío)")
    parser.add_argument("--no-csv", action="store_true", help="No usar hosts.csv aunque exista; preguntar IPs manualmente")
    args = parser.parse_args()

    hosts = []  # lista de dicts con keys: ip, username, password, share

    if not args.no_csv:
        hosts = read_hosts_from_csv(HOSTS_CSV)

    if not hosts:
        print("No se encontró hosts.csv o está vacío. Puedes crear un archivo 'hosts.csv' con columnas: ip,username,password,share")
        print("Ingresa las IPs manualmente (una por línea). Deja una línea vacía para terminar.")
        while True:
            ip = input("IP (enter para terminar): ").strip()
            if not ip:
                break
            user = input(f"Usuario para {ip} (enter = usar 'monitor'): ").strip() or "monitor"
            pwd = input(f"Password para {ip} (enter = dejar vacío): ").strip()
            share = input(f"Share para {ip} (enter = IPC$): ").strip() or "IPC$"
            hosts.append({"ip": ip, "username": user, "password": pwd, "share": share})

    # pedir contraseña por defecto opcional
    default_password = ""
    if args.ask_password:
        default_password = getpass.getpass("Contraseña por defecto (no se mostrará): ")

    if not hosts:
        print("No hay hosts para procesar. Saliendo.")
        sys.exit(0)

    print(f"Procesando {len(hosts)} hosts...\n")

    results = []

    for row in hosts:
        ip = row.get("ip")
        if not ip:
            continue
        username = row.get("username") or "monitor"
        password = row.get("password") or default_password or ""
        share = row.get("share") or "IPC$"

        if not password:
            # si no hay contraseña en CSV ni por defecto, preguntamos (pero no la mostramos)
            password = getpass.getpass(f"Contraseña para {username}@{ip} (no se mostrará): ")

        print(f"-> Procesando {ip} (user: {username}, share: {share})")

        if args.use_cmdkey:
            rc, out = cmdkey_store(ip, username, password)
            mode = "cmdkey"
        else:
            rc, out = netuse_authenticate(ip, username, password, share)
            mode = "net use"

        if rc == 0:
            print(f"   [OK] {ip} ({mode})")
            results.append((ip, "OK", mode))
        else:
            print(f"   [ERROR rc={rc}] {ip} ({mode})")
            if out:
                print("   ->", out.replace('\n', '\n      '))
            results.append((ip, f"ERROR rc={rc}", out))

    # guardar resumen
    save_results_csv(results)
    print(f"\nResumen guardado en {RESULTS_CSV}.")
    print("Usa 'net use' para ver sesiones activas o 'cmdkey /list' para ver credenciales guardadas.")


if __name__ == '__main__':
    main()
