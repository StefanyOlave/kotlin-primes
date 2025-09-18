#!/usr/bin/env python3
"""
microkernel_sim.py
Prototipo simple: microkernel simulado + CLI.
Funcionalidades:
 - run <name> : crea proceso simulado
 - ps         : lista procesos
 - meminfo    : muestra memoria simulada
 - cpu        : muestra uso de CPU simulado
 - msg send <pid> "texto" : envía mensaje
 - recv <pid> : recibe mensajes de un proceso
 - ls         : lista archivos en fs simulado
 - read <file>
 - write <file> "contenido"
 - help
 - exit
"""
import threading, time, shlex, queue
from dataclasses import dataclass, field
from typing import Dict

# -----------------------------
# Definición de estructuras
# -----------------------------
@dataclass
class Process:
    pid: int
    name: str
    state: str = "running"
    memory_kb: int = 10
    inbox: queue.Queue = field(default_factory=queue.Queue)

class MicrokernelSim:
    def __init__(self):   # ✅ corregido
        self.next_pid = 1
        self.lock = threading.Lock()
        self.procs: Dict[int, Process] = {}
        self.fs = {"README.txt": "Este es un fs simulado.\n", "notes.txt": ""}
        self.cpu_usage = 5.0  # porcentaje simulado
        self.total_memory_kb = 1024*512  # 512MB simulado
    
    # ---- Procesos ----
    def create_process(self, name):
        with self.lock:
            pid = self.next_pid
            self.next_pid += 1
            p = Process(pid=pid, name=name)
            self.procs[pid] = p
            return pid

    def list_processes(self):
        with self.lock:
            return list(self.procs.values())

    # ---- Memoria ----
    def meminfo(self):
        used = sum(p.memory_kb for p in self.procs.values())
        return {"total_kb": self.total_memory_kb, "used_kb": used, "free_kb": self.total_memory_kb-used}

    # ---- CPU ----
    def cpuinfo(self):
        return {"cpu_usage": self.cpu_usage}

    # ---- Mensajes IPC ----
    def send_message(self, pid, msg):
        with self.lock:
            if pid not in self.procs:
                return False, "PID no existe"
            self.procs[pid].inbox.put(msg)
            return True, "Mensaje enviado"

    def recv_messages(self, pid):
        with self.lock:
            if pid not in self.procs:
                return False, []
            msgs = []
            q = self.procs[pid].inbox
            while not q.empty():
                msgs.append(q.get_nowait())
            return True, msgs

    # ---- Sistema de archivos simulado ----
    def ls(self, path="/"):
        return list(self.fs.keys())

    def read_file(self, fname):
        if fname in self.fs:
            return True, self.fs[fname]
        return False, "Archivo no existe"

    def write_file(self, fname, content):
        self.fs[fname] = self.fs.get(fname, "") + content
        return True, "Escrito"

# -----------------------------
# Instancia del kernel
# -----------------------------
kernel = MicrokernelSim()

def kernel_background():
    # Simula cambios en CPU
    while True:
        time.sleep(2)
        kernel.cpu_usage = max(0.1, min(99.9, kernel.cpu_usage + (0.5 - time.time() % 1)))
threading.Thread(target=kernel_background, daemon=True).start()

# -----------------------------
# CLI
# -----------------------------
def print_help():
    print("Comandos:")
    print(" run <name>")
    print(" ps")
    print(" meminfo")
    print(" cpu")
    print(' msg send <pid> "texto"')
    print(" recv <pid>")
    print(" ls")
    print(' read <file>')
    print(' write <file> \"contenido\"')
    print(" help")
    print(" exit")

def main():
    print("Microkernel simulado CLI. Escriba 'help'.")
    while True:
        try:
            line = input("> ")
        except EOFError:
            break
        if not line.strip():
            continue
        parts = shlex.split(line)
        if not parts:
            continue
        cmd = parts[0]

        if cmd == "help":
            print_help()

        elif cmd == "run":
            if len(parts) < 2:
                print("Uso: run <name>")
                continue
            name = parts[1]
            pid = kernel.create_process(name)
            print(f"Proceso creado: PID {pid}, nombre={name}")

        elif cmd == "ps":
            procs = kernel.list_processes()
            print(f"{'PID':<6} {'NAME':<15} {'STATE':<10} {'MEM(kb)':<8}")
            for p in procs:
                print(f"{p.pid:<6} {p.name:<15} {p.state:<10} {p.memory_kb:<8}")

        elif cmd == "meminfo":
            m = kernel.meminfo()
            print(f"Total_kb: {m['total_kb']}, Used_kb: {m['used_kb']}, Free_kb: {m['free_kb']}")

        elif cmd == "cpu":
            c = kernel.cpuinfo()
            print(f"Uso de CPU simulado: {c['cpu_usage']:.2f}%")

        elif cmd == "msg":
            if len(parts) >= 4 and parts[1] == "send":
                try:
                    pid = int(parts[2])
                except:
                    print("PID inválido")
                    continue
                msg = " ".join(parts[3:])
                ok, res = kernel.send_message(pid, msg)
                print(res if ok else f"Error: {res}")
            else:
                print("Uso: msg send <pid> \"texto\"")

        elif cmd == "recv":
            if len(parts) < 2:
                print("Uso: recv <pid>")
                continue
            pid = int(parts[1])
            ok, msgs = kernel.recv_messages(pid)
            if not ok:
                print("PID no existe")
            else:
                if not msgs:
                    print("<no messages>")
                else:
                    for m in msgs:
                        print("MSG:", m)

        elif cmd == "ls":
            items = kernel.ls()
            for it in items:
                print(it)

        elif cmd == "read":
            if len(parts) < 2:
                print("Uso: read <file>")
                continue
            ok, content = kernel.read_file(parts[1])
            if not ok:
                print("Error:", content)
            else:
                print("--- file content ---")
                print(content)
                print("--------------------")

        elif cmd == "write":
            if len(parts) < 3:
                print('Uso: write <file> "contenido"')
                continue
            fname = parts[1]
            content = " ".join(parts[2:])
            ok, res = kernel.write_file(fname, content)
            print(res)

        elif cmd == "exit":
            print("Saliendo...")
            break

        else:
            print("Comando no reconocido. help para ayuda.")

if __name__ == "__main__":   # ✅ corregido
    main()
