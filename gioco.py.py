# ============================================
# PARTE 1 — IMPORT, COSTANTI, DATI DI BASE
# ============================================

import pygame
import sys
import random
import json
import socket
import threading
import os

pygame.init()

LARG, ALT = 960, 640
TILE = 32
screen = pygame.display.set_mode((LARG, ALT))
pygame.display.set_caption("D&D Dungeon Deluxe")
clock = pygame.time.Clock()

# Colori
NERO   = (0, 0, 0)
BIANCO = (255, 255, 255)
ROSSO  = (200, 40, 40)
VERDE  = (40, 200, 40)
GIALLO = (220, 220, 40)
BLU    = (40, 40, 200)
VIOLA  = (160, 60, 200)
GRIGIO = (80, 80, 80)

FONT_SMALL  = pygame.font.SysFont("consolas", 18)
FONT_MEDIUM = pygame.font.SysFont("consolas", 24)
FONT_BIG    = pygame.font.SysFont("consolas", 32)

# ----------------- RAZZE / CLASSI -----------------
RAZZE = {
    "Umano":   {"hp": 30, "mana": 20},
    "Elfo":    {"hp": 25, "mana": 30},
    "Nano":    {"hp": 40, "mana": 15},
    "Orco":    {"hp": 45, "mana": 10},
}

CLASSI = {
    "Guerriero": {"hp_bonus": 10, "mana_bonus": 0},
    "Mago":      {"hp_bonus": -5, "mana_bonus": 20},
    "Ladro":     {"hp_bonus": 0, "mana_bonus": 5},
    "Chierico":  {"hp_bonus": 5, "mana_bonus": 10},
}

# ----------------- RARITÀ -----------------
RARITA_COLORI = {
    "comune":      BIANCO,
    "non comune":  BLU,
    "raro":        VIOLA,
    "epico":       (255, 100, 0),
    "leggendario": GIALLO,
}

# ----------------- ARMI / ARMATURE / POZIONI / MAGIE -----------------
ARMI_BASE = [
    {"nome": "Spada di Ferro",      "danno": 4,  "rarita": "comune"},
    {"nome": "Pugnale Affilato",    "danno": 3,  "rarita": "comune"},
    {"nome": "Ascia da Battaglia",  "danno": 6,  "rarita": "non comune"},
    {"nome": "Lama dell’Ombra",     "danno": 9,  "rarita": "raro"},
    {"nome": "Spada del Drago",     "danno": 13, "rarita": "epico"},
    {"nome": "Lama del Destino",    "danno": 16, "rarita": "leggendario"},
]

ARMATURE_BASE = [
    {"nome": "Tunica di Stoffa",    "difesa": 1, "rarita": "comune"},
    {"nome": "Cotta di Maglia",     "difesa": 3, "rarita": "non comune"},
    {"nome": "Armatura di Piastre", "difesa": 5, "rarita": "raro"},
    {"nome": "Scudo del Guardiano", "difesa": 7, "rarita": "epico"},
    {"nome": "Armatura del Re",     "difesa": 9, "rarita": "leggendario"},
]

POZIONI_BASE = [
    {"nome": "Pozione di Cura Piccola", "tipo": "cura", "valore": 10},
    {"nome": "Pozione di Cura Grande",  "tipo": "cura", "valore": 25},
    {"nome": "Pozione di Mana",         "tipo": "mana", "valore": 15},
]

MAGIE_BASE = [
    {"nome": "Dardo Magico", "costo": 5,  "danno": 6},
    {"nome": "Palla di Fuoco","costo": 10,"danno": 12},
    {"nome": "Cura",          "costo": 8, "cura": 10},
]

def draw_text_center(text, font, color, y):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(LARG//2, y))
    screen.blit(surf, rect)

def draw_text_left(text, font, color, x, y):
    surf = font.render(text, True, color)
    screen.blit(surf, (x, y))

def arma_random():
    pesi = {"comune":50,"non comune":25,"raro":15,"epico":7,"leggendario":3}
    pool = []
    for a in ARMI_BASE:
        pool.append((a, pesi[a["rarita"]]))
    tot = sum(p for _,p in pool)
    r = random.randint(1, tot)
    acc = 0
    for arma, peso in pool:
        acc += peso
        if r <= acc:
            return arma.copy()

def armatura_random():
    pesi = {"comune":50,"non comune":25,"raro":15,"epico":7,"leggendario":3}
    pool = []
    for a in ARMATURE_BASE:
        pool.append((a, pesi[a["rarita"]]))
    tot = sum(p for _,p in pool)
    r = random.randint(1, tot)
    acc = 0
    for arm, peso in pool:
        acc += peso
        if r <= acc:
            return arm.copy()

def pozione_random():
    return random.choice(POZIONI_BASE).copy()

def magia_random():
    return random.choice(MAGIE_BASE).copy()
# ============================================
# PARTE 2 — ENTITÀ, INVENTARIO, HUD
# ============================================

class Player:
    def __init__(self, razza, classe, x, y):
        base = RAZZE[razza]
        bonus = CLASSI[classe]
        self.razza = razza
        self.classe = classe
        self.max_hp = base["hp"] + bonus["hp_bonus"]
        self.max_mana = base["mana"] + bonus["mana_bonus"]
        self.hp = self.max_hp
        self.mana = self.max_mana
        self.rect = pygame.Rect(x, y, TILE, TILE)
        self.vel = 3

        self.arma = arma_random()
        self.armatura = armatura_random()
        self.inventario = []
        # di base qualche oggetto
        self.inventario.append(arma_random())
        self.inventario.append(armatura_random())
        self.inventario.append(pozione_random())
        self.magie = [magia_random()]

    def move(self, dx, dy, walls):
        new = self.rect.move(dx, dy)
        if not any(new.colliderect(w) for w in walls):
            self.rect = new

    def draw(self):
        pygame.draw.rect(screen, VERDE, self.rect)
        # HUD
        pygame.draw.rect(screen, ROSSO, (10, 10, 200, 12))
        pygame.draw.rect(screen, VERDE, (10, 10, 200*(self.hp/self.max_hp), 12))
        pygame.draw.rect(screen, BLU, (10, 26, 200, 12))
        pygame.draw.rect(screen, (80,80,255), (10, 26, 200*(self.mana/self.max_mana), 12))

        draw_text_left(f"{self.razza} {self.classe}", FONT_SMALL, BIANCO, 10, 44)
        draw_text_left(f"Arma: {self.arma['nome']} ({self.arma['danno']})", FONT_SMALL, BIANCO, 10, 64)
        draw_text_left(f"Armatura: {self.armatura['nome']} ({self.armatura['difesa']})", FONT_SMALL, BIANCO, 10, 84)

class Mob:
    def __init__(self, x, y, nome="Mostro Rosso"):
        self.rect = pygame.Rect(x, y, TILE, TILE)
        self.nome = nome
        self.max_hp = 25
        self.hp = self.max_hp
        self.alive = True

    def draw(self):
        if self.alive:
            pygame.draw.rect(screen, ROSSO, self.rect)

class ProiettileMagia:
    def __init__(self, x, y, dx, dy, danno):
        self.rect = pygame.Rect(x, y, TILE//2, TILE//2)
        self.dx = dx
        self.dy = dy
        self.danno = danno
        self.vivo = True

    def update(self, walls):
        self.rect.x += self.dx
        self.rect.y += self.dy
        if any(self.rect.colliderect(w) for w in walls):
            self.vivo = False

def apri_inventario(player):
    selezione = 0
    while True:
        screen.fill((15,15,20))
        draw_text_center("INVENTARIO — F per chiudere, INVIO per equipaggiare/uso", FONT_MEDIUM, GIALLO, 80)
        if not player.inventario:
            draw_text_center("Inventario vuoto", FONT_MEDIUM, BIANCO, 200)
        else:
            for i, item in enumerate(player.inventario):
                y = 160 + i*30
                col = VERDE if i == selezione else BIANCO
                if "danno" in item:
                    txt = f"Arma: {item['nome']} ({item['danno']}) [{item['rarita']}]"
                elif "difesa" in item:
                    txt = f"Armatura: {item['nome']} ({item['difesa']}) [{item['rarita']}]"
                elif item.get("tipo") == "cura":
                    txt = f"Pozione Cura: +{item['valore']} HP"
                elif item.get("tipo") == "mana":
                    txt = f"Pozione Mana: +{item['valore']} Mana"
                else:
                    txt = item["nome"]
                draw_text_left(txt, FONT_SMALL, col, 200, y)

        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_f:
                    return
                if e.key == pygame.K_UP and player.inventario:
                    selezione = (selezione - 1) % len(player.inventario)
                if e.key == pygame.K_DOWN and player.inventario:
                    selezione = (selezione + 1) % len(player.inventario)
                if e.key == pygame.K_RETURN and player.inventario:
                    item = player.inventario[selezione]
                    # equip/uso
                    if "danno" in item:
                        player.arma = item
                    elif "difesa" in item:
                        player.armatura = item
                    elif item.get("tipo") == "cura":
                        player.hp = min(player.max_hp, player.hp + item["valore"])
                        player.inventario.pop(selezione)
                    elif item.get("tipo") == "mana":
                        player.mana = min(player.max_mana, player.mana + item["valore"])
                        player.inventario.pop(selezione)
                        # ============================================
# PARTE 3 — STANZE, PORTE, INDOVINELLI
# ============================================

class Stanza:
    def __init__(self, index):
        self.index = index
        self.walls = []
        self.mobs = []
        self.loot = []
        self.porta = None
        self.crea_geometria()
        self.crea_contenuto()

    def crea_geometria(self):
        cols = LARG // TILE
        rows = ALT // TILE
        # muri perimetrali
        for x in range(cols):
            self.walls.append(pygame.Rect(x*TILE, 0, TILE, TILE))
            self.walls.append(pygame.Rect(x*TILE, (rows-1)*TILE, TILE, TILE))
        for y in range(rows):
            self.walls.append(pygame.Rect(0, y*TILE, TILE, TILE))
            self.walls.append(pygame.Rect((cols-1)*TILE, y*TILE, TILE, TILE))
        # qualche muro interno
        for _ in range(15):
            rx = random.randint(2, cols-3)
            ry = random.randint(2, rows-3)
            self.walls.append(pygame.Rect(rx*TILE, ry*TILE, TILE, TILE))
        # porta gialla sul lato destro
        self.porta = pygame.Rect(LARG - TILE*2, ALT//2 - TILE, TILE, TILE*2)

    def crea_contenuto(self):
        # mob rosso al centro-ish
        m = Mob(LARG//2, ALT//2)
        self.mobs.append(m)
        # qualche loot
        for _ in range(random.randint(1,3)):
            while True:
                rx = random.randint(2, (LARG//TILE)-3)
                ry = random.randint(2, (ALT//TILE)-3)
                r = pygame.Rect(rx*TILE, ry*TILE, TILE, TILE)
                if not any(r.colliderect(w) for w in self.walls):
                    tipo = random.choice(["arma","armatura","pozione"])
                    if tipo=="arma":
                        self.loot.append((r, arma_random()))
                    elif tipo=="armatura":
                        self.loot.append((r, armatura_random()))
                    else:
                        self.loot.append((r, pozione_random()))
                    break

def crea_dungeon(num=10):
    # puoi portarlo a 70 quando vuoi
    return [Stanza(i) for i in range(num)]

INDOVINELLI = [
    {
        "domanda": "Sono sempre davanti a te ma non puoi vedermi. Chi sono?",
        "soluzioni": ["futuro","il futuro"]
    },
    {
        "domanda": "Più è grande, meno si vede. Cos'è?",
        "soluzioni": ["buio","il buio","oscurità","l'oscurità"]
    },
]

def fai_indovinello(player):
    dati = random.choice(INDOVINELLI)
    domanda = dati["domanda"]
    soluzioni = dati["soluzioni"]
    testo = ""
    while True:
        screen.fill(NERO)
        draw_text_center("INDOVINELLO", FONT_BIG, GIALLO, 120)
        draw_text_center(domanda, FONT_MEDIUM, BIANCO, 200)
        draw_text_center("Risposta:", FONT_MEDIUM, BIANCO, 260)
        draw_text_center(testo, FONT_MEDIUM, VERDE, 300)
        draw_text_center("Invio = conferma, ESC = annulla", FONT_SMALL, GRIGIO, 360)
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return False
                if e.key == pygame.K_RETURN:
                    if testo.lower().strip() in soluzioni:
                        return True
                    else:
                        player.hp = max(0, player.hp - 5)
                        return False
                if e.key == pygame.K_BACKSPACE:
                    testo = testo[:-1]
                else:
                    if e.unicode.isprintable() and len(testo) < 25:
                        testo += e.unicode
                        # ============================================
# PARTE 4 — COMBATTIMENTO A TURNI (Q / M)
# ============================================

def combattimento_turni(player, mob):
    turno = "player"
    log = "Inizia il combattimento!"
    magia_selezionata = 0

    while mob.hp > 0 and player.hp > 0:
        screen.fill(NERO)
        draw_text_center("COMBATTIMENTO!", FONT_BIG, GIALLO, 80)
        draw_text_center(f"Tu: {player.hp}/{player.max_hp} HP  |  Mana: {player.mana}/{player.max_mana}", FONT_MEDIUM, VERDE, 140)
        draw_text_center(f"Nemico: {mob.hp}/{mob.max_hp} HP", FONT_MEDIUM, ROSSO, 180)
        draw_text_center("Q = Attacco fisico  |  M = Magia  |  F = Inventario", FONT_SMALL, BIANCO, 230)
        draw_text_center(log, FONT_SMALL, GRIGIO, 270)

        # lista magie
        if player.magie:
            for i, mg in enumerate(player.magie):
                y = 320 + i*24
                col = VERDE if i == magia_selezionata else BIANCO
                txt = f"{mg['nome']} (costo {mg['costo']})"
                draw_text_left(txt, FONT_SMALL, col, 200, y)
        else:
            draw_text_center("Nessuna magia conosciuta", FONT_SMALL, GRIGIO, 320)

        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and turno == "player":
                if e.key == pygame.K_q:
                    dmg = player.arma["danno"]
                    mob.hp -= dmg
                    log = f"Hai colpito con {player.arma['nome']} per {dmg} danni!"
                    turno = "mob"
                elif e.key == pygame.K_m and player.magie:
                    mg = player.magie[magia_selezionata]
                    if player.mana >= mg["costo"]:
                        player.mana -= mg["costo"]
                        if "danno" in mg:
                            mob.hp -= mg["danno"]
                            log = f"Lanci {mg['nome']}! {mg['danno']} danni."
                        elif "cura" in mg:
                            player.hp = min(player.max_hp, player.hp + mg["cura"])
                            log = f"Lanci {mg['nome']}! Recuperi {mg['cura']} HP."
                        turno = "mob"
                    else:
                        log = "Mana insufficiente!"
                elif e.key == pygame.K_f:
                    apri_inventario(player)
                elif e.key == pygame.K_UP and player.magie:
                    magia_selezionata = (magia_selezionata - 1) % len(player.magie)
                elif e.key == pygame.K_DOWN and player.magie:
                    magia_selezionata = (magia_selezionata + 1) % len(player.magie)

        if turno == "mob" and mob.hp > 0:
            pygame.time.wait(600)
            danno_base = 6
            riduzione = player.armatura["difesa"]
            dmg = max(1, danno_base - riduzione)
            player.hp -= dmg
            log = f"{mob.nome} ti colpisce per {dmg} danni!"
            turno = "player"

    return player.hp > 0
# ============================================
# PARTE 5 — GAME LOOP SINGLE COMPLETO
# ============================================

def game_loop_single():
    dungeon = crea_dungeon(70)
    stanza_corrente = 0

    # scelta razza/classe
    razza = scegli_razza()
    classe = scegli_classe()
    player = Player(razza, classe, 3*TILE, 3*TILE)

    running = True
    while running:
        dt = clock.tick(60)

        # EVENTI
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_f:
                    apri_inventario(player)

        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_w]: dy = -player.vel
        if keys[pygame.K_s]: dy =  player.vel
        if keys[pygame.K_a]: dx = -player.vel
        if keys[pygame.K_d]: dx =  player.vel

        stanza = dungeon[stanza_corrente]

        # MOVIMENTO
        player.move(dx, dy, stanza.walls)

        # TRIGGER COMBATTIMENTO (stile Pokémon: se ti avvicini)
        for mob in stanza.mobs:
            if mob.alive and player.rect.colliderect(mob.rect.inflate(40,40)):
                vinto = combattimento_turni(player, mob)
                if not vinto:
                    screen.fill(NERO)
                    draw_text_center("SEI MORTO", FONT_BIG, ROSSO, ALT//2)
                    pygame.display.flip()
                    pygame.time.wait(1500)
                    return
                mob.alive = False

        # RACCOLTA LOOT
        nuova_lista = []
        for r, item in stanza.loot:
            if player.rect.colliderect(r):
                player.inventario.append(item)
            else:
                nuova_lista.append((r, item))
        stanza.loot = nuova_lista

        # PORTA GIALLA → INDOVINELLO
        if player.rect.colliderect(stanza.porta):
            ok = fai_indovinello(player)
            if ok:
                stanza_corrente = (stanza_corrente + 1) % len(dungeon)
                player.rect.x = 3*TILE
                player.rect.y = 3*TILE
            else:
                # i -5 HP li abbiamo già tolti in fai_indovinello
                pass

        # DISEGNO
        screen.fill(NERO)

        # muri
        for w in stanza.walls:
            pygame.draw.rect(screen, GRIGIO, w)

        # porta
        pygame.draw.rect(screen, GIALLO, stanza.porta)

        # mob
        for mob in stanza.mobs:
            mob.draw()

        # loot
        for r, item in stanza.loot:
            col = RARITA_COLORI.get(item.get("rarita","comune"), BIANCO)
            pygame.draw.rect(screen, col, r)

        # player
        player.draw()

        # info stanza
        draw_text_left(f"Stanza {stanza_corrente+1}/70", FONT_SMALL, BIANCO, LARG-180, 10)

        pygame.display.flip()
        # ============================================
# PARTE 6 — MENU, SCELTA RAZZA, SCELTA CLASSE
# ============================================

def scegli_razza():
    opzioni = list(RAZZE.keys())
    sel = 0
    while True:
        screen.fill(NERO)
        draw_text_center("SCEGLI LA RAZZA", FONT_BIG, GIALLO, 120)
        for i, r in enumerate(opzioni):
            y = 220 + i*40
            col = VERDE if i == sel else BIANCO
            stats = RAZZE[r]
            draw_text_left(
                f"{r} (HP {stats['hp']} / Mana {stats['mana']})",
                FONT_MEDIUM, col, 260, y
            )
        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    sel = (sel - 1) % len(opzioni)
                if e.key == pygame.K_DOWN:
                    sel = (sel + 1) % len(opzioni)
                if e.key == pygame.K_RETURN:
                    return opzioni[sel]

def scegli_classe():
    opzioni = list(CLASSI.keys())
    sel = 0
    while True:
        screen.fill(NERO)
        draw_text_center("SCEGLI LA CLASSE", FONT_BIG, GIALLO, 120)
        for i, c in enumerate(opzioni):
            y = 220 + i*40
            col = VERDE if i == sel else BIANCO
            bonus = CLASSI[c]
            draw_text_left(
                f"{c} (+HP {bonus['hp_bonus']} / +Mana {bonus['mana_bonus']})",
                FONT_MEDIUM, col, 260, y
            )
        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    sel = (sel - 1) % len(opzioni)
                if e.key == pygame.K_DOWN:
                    sel = (sel + 1) % len(opzioni)
                if e.key == pygame.K_RETURN:
                    return opzioni[sel]

def menu_principale():
    while True:
        screen.fill(NERO)
        draw_text_center("D&D DUNGEON DELUXE", FONT_BIG, GIALLO, 200)
        draw_text_center("1) Gioco Singolo", FONT_MEDIUM, BIANCO, 300)
        draw_text_center("2) Multiplayer LAN", FONT_MEDIUM, BIANCO, 350)
        draw_text_center("3) Esci", FONT_MEDIUM, BIANCO, 400)
        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_1:
                    return "single"
                if e.key == pygame.K_2:
                    return "multi"
                if e.key == pygame.K_3:
                    pygame.quit(); sys.exit()
                    # ============================================
# PARTE 7 — NETWORKING LAN (SERVER + CLIENT)
# ============================================

PORTA = 5000

net_socket = None
net_id = None
other_players = {}   # id → {"x":..., "y":..., "stanza":..., "color":...}
server_running = False


def server_loop():
    """Server LAN: accetta client e inoltra stati."""
    global server_running
    server_running = True

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", PORTA))
    srv.listen()

    clients = {}
    next_id = 1
    lock = threading.Lock()

    def handle_client(cid, conn):
        nonlocal clients
        try:
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                try:
                    msg = json.loads(data.decode("utf-8"))
                except:
                    continue

                if msg.get("type") == "state":
                    with lock:
                        if cid in clients:
                            clients[cid]["x"] = msg["x"]
                            clients[cid]["y"] = msg["y"]
                            clients[cid]["stanza"] = msg["stanza"]
                            clients[cid]["color"] = msg["color"]
        finally:
            with lock:
                if cid in clients:
                    del clients[cid]
            conn.close()

    def broadcast_loop():
        while server_running:
            pygame.time.wait(50)
            with lock:
                payload = {
                    "type": "all_states",
                    "players": [
                        {
                            "id": cid,
                            "x": info["x"],
                            "y": info["y"],
                            "stanza": info["stanza"],
                            "color": info["color"]
                        }
                        for cid, info in clients.items()
                    ]
                }
            data = json.dumps(payload).encode("utf-8")

            with lock:
                dead = []
                for cid, info in clients.items():
                    try:
                        info["sock"].sendall(data)
                    except:
                        dead.append(cid)
                for cid in dead:
                    del clients[cid]

    threading.Thread(target=broadcast_loop, daemon=True).start()

    while server_running:
        try:
            conn, addr = srv.accept()
        except:
            break

        with lock:
            cid = next_id
            next_id += 1
            clients[cid] = {
                "sock": conn,
                "x": 3*TILE,
                "y": 3*TILE,
                "stanza": 0,
                "color": (40, 200, 40)
            }

        # invia ID al nuovo client
        welcome = {"type": "welcome", "id": cid}
        conn.sendall(json.dumps(welcome).encode("utf-8"))

        threading.Thread(target=handle_client, args=(cid, conn), daemon=True).start()


def avvia_server():
    t = threading.Thread(target=server_loop, daemon=True)
    t.start()


def ricevi_loop(sock):
    """Thread client: riceve stati degli altri giocatori."""
    global other_players, net_id
    while True:
        try:
            data = sock.recv(4096)
            if not data:
                break
            msg = json.loads(data.decode("utf-8"))

            if msg.get("type") == "welcome":
                net_id = msg["id"]

            elif msg.get("type") == "all_states":
                temp = {}
                for p in msg["players"]:
                    temp[p["id"]] = {
                        "x": p["x"],
                        "y": p["y"],
                        "stanza": p["stanza"],
                        "color": tuple(p["color"])
                    }
                other_players = temp

        except:
            break


def connetti_al_server(ip):
    global net_socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((ip, PORTA))
    net_socket = s
    threading.Thread(target=ricevi_loop, args=(s,), daemon=True).start()


def invia_stato(player, stanza_corrente):
    if net_socket is None:
        return
    msg = {
        "type": "state",
        "x": player.rect.x,
        "y": player.rect.y,
        "stanza": stanza_corrente,
        "color": player.colore if hasattr(player, "colore") else (40,200,40)
    }
    try:
        net_socket.sendall(json.dumps(msg).encode("utf-8"))
    except:
        pass
    # ============================================
# PARTE 8 — LOOP MULTIPLAYER + MAIN
# ============================================

def game_loop_multi(is_host=False, ip=None):
    global other_players

    # HOST → avvia server e si connette a sé stesso
    if is_host:
        avvia_server()
        pygame.time.wait(300)
        connetti_al_server("127.0.0.1")
        colore = (40, 200, 40)
    else:
        connetti_al_server(ip)
        colore = (40, 120, 255)

    dungeon = crea_dungeon(70)
    stanza_corrente = 0

    # player locale
    player = Player("Umano", "Guerriero", 3*TILE, 3*TILE)
    player.colore = colore

    running = True
    while running:
        dt = clock.tick(60)

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_f:
                    apri_inventario(player)

        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_w]: dy = -player.vel
        if keys[pygame.K_s]: dy =  player.vel
        if keys[pygame.K_a]: dx = -player.vel
        if keys[pygame.K_d]: dx =  player.vel

        stanza = dungeon[stanza_corrente]

        # movimento
        player.move(dx, dy, stanza.walls)

        # invio stato al server
        invia_stato(player, stanza_corrente)

        # cambio stanza (porta gialla)
        if player.rect.colliderect(stanza.porta):
            ok = fai_indovinello(player)
            if ok:
                stanza_corrente = (stanza_corrente + 1) % len(dungeon)
                player.rect.x = 3*TILE
                player.rect.y = 3*TILE

        # disegno
        screen.fill(NERO)

        # muri
        for w in stanza.walls:
            pygame.draw.rect(screen, GRIGIO, w)

        # porta
        pygame.draw.rect(screen, GIALLO, stanza.porta)

        # mob
        for mob in stanza.mobs:
            mob.draw()

        # loot
        for r, item in stanza.loot:
            col = RARITA_COLORI.get(item.get("rarita","comune"), BIANCO)
            pygame.draw.rect(screen, col, r)

        # player locale
        player.draw()

        # altri giocatori
        for pid, info in other_players.items():
            if pid == net_id:
                continue
            if info["stanza"] == stanza_corrente:
                pygame.draw.rect(
                    screen,
                    info["color"],
                    pygame.Rect(info["x"], info["y"], TILE, TILE)
                )

        draw_text_left("MULTIPLAYER LAN", FONT_SMALL, BIANCO, 10, ALT-30)

        pygame.display.flip()


def main():
    while True:
        scelta = menu_principale()

        if scelta == "single":
            game_loop_single()

        elif scelta == "multi":
            # piccolo menu multiplayer
            screen.fill(NERO)
            draw_text_center("1) HOST", FONT_MEDIUM, BIANCO, 300)
            draw_text_center("2) JOIN", FONT_MEDIUM, BIANCO, 350)
            pygame.display.flip()

            sub = None
            while sub is None:
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        pygame.quit(); sys.exit()
                    if e.type == pygame.KEYDOWN:
                        if e.key == pygame.K_1:
                            sub = "host"
                        if e.key == pygame.K_2:
                            sub = "join"

            if sub == "host":
                game_loop_multi(is_host=True)

            elif sub == "join":
                import easygui
                ip = easygui.enterbox("Inserisci IP del server:")
                if ip:
                    game_loop_multi(is_host=False, ip=ip)

        elif scelta == "exit":
            pygame.quit()
            sys.exit()


if __name__ == "__main__":
    main()
