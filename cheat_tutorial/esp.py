# Se você tem preguiça de pegar os offsets do seu jogo, pode recorrer ao unknowncheats.me, se quiser.
# Mas não recomendo isso, pois perde completamente o sentido de aprender como o jogo funciona.
# Acredite em mim: quanto mais você tentar descobrir as coisas por conta própria,
# mais fácil todo o processo se torna.

import struct
import pymem
from world_to_screen import world_to_screen  # função do módulo separado
from overlay import Overlay                   # classe do módulo separado

# Inicialização do overlay
overlay = Overlay()
SCREEN_SIZE = (1920, 1080)  # Ajuste para sua resolução

# Abre o processo do jogo
try:
    pm = pymem.Pymem("cstrike_win64.exe")
except pymem.exception.ProcessNotFound:
    print("Processo do jogo não encontrado. Verifique se o jogo está aberto.")
    exit(1)

# Obtém as bases dos módulos
client_base = pymem.process.module_from_name(pm.process_handle, "client.dll").lpBaseOfDll
engine_base = pymem.process.module_from_name(pm.process_handle, "engine.dll").lpBaseOfDll

# Offsets (verifique se estão atualizados para a versão do jogo)
ENTITY_LIST_OFFSET = 0x6098C8      # client.dll + offset para a lista de entidades, não é static.
ENTITY_STRIDE = 0x20                # Distância entre ponteiros de entidades na lista
VIEWMATRIX_OFFSET = 0x6A1BD0        # engine.dll + offset para a view matrix
HEALTH_OFFSET = 0xD0                # No tutorial eu removi esse offset do address que a gente achou dos bots, este offset é static.
ORIGIN_OFFSET = 0x308               # Deslocamento para a posição (pés) da entidade
HEAD_HEIGHT = 64                     # Altura aproximada do boneco (pés → cabeça, eu acho sei la)

# Endereços calculados
entity_list = client_base + ENTITY_LIST_OFFSET
viewmatrix_addr = engine_base + VIEWMATRIX_OFFSET

# Loop principal
while True:
    # Processa eventos e limpa a tela (retorna False se o usuário fechou a overlay)
    if not overlay.refresh():
        break

    entities = []  # Lista para armazenar as entidades visíveis neste frame

    # Itera sobre possíveis índices de entidades (geralmente até 24 jogadores)
    for i in range(24):
        try:
            # Lê o ponteiro para a entidade no índice i
            entity_ptr = pm.read_ulonglong(entity_list + ENTITY_STRIDE * i)
            if not entity_ptr:
                continue  # Ponteiro nulo, entidade não existe

            # Lê a vida da entidade
            health = pm.read_int(entity_ptr + HEALTH_OFFSET)
            if not (1 < health < 101):
                continue  # Morto ou inválido

            # Define a cor (azul) – pode ser alterada conforme necessidade
            color = (0, 0, 255)  # RGB

            # Lê as coordenadas dos pés (origin)
            feet_x = pm.read_float(entity_ptr + ORIGIN_OFFSET)
            feet_y = pm.read_float(entity_ptr + ORIGIN_OFFSET + 4)
            feet_z = pm.read_float(entity_ptr + ORIGIN_OFFSET + 8)

            # Estima a posição da cabeça (adiciona altura)
            head_z = feet_z + HEAD_HEIGHT

            # Lê a view matrix (16 floats)
            raw_matrix = pm.read_bytes(viewmatrix_addr, 64)
            viewmatrix = struct.unpack('<16f', raw_matrix)

            # Converte pés e cabeça para coordenadas de tela
            feet_2d = world_to_screen(viewmatrix, (feet_x, feet_y, feet_z), SCREEN_SIZE)
            head_2d = world_to_screen(viewmatrix, (feet_x, feet_y, head_z), SCREEN_SIZE)

            # Verifica se os pés estão visíveis (coordenadas diferentes de (0,0))
            if feet_2d != (0, 0) and head_2d != (0, 0):
                # Calcula altura e largura do retângulo
                height = feet_2d[1] - head_2d[1]
                if height <= 0:
                    continue  # Evita valores negativos (entidade atrás ou fora da tela)

                width = height / 2.5

                # Adiciona as informações à lista para desenho
                entities.append({
                    'x': head_2d[0] - width / 2,
                    'y': head_2d[1],
                    'w': width,
                    'h': height,
                    'health': health
                })

        except Exception:
            # Qualquer erro (leitura inválida, etc.) ignora e passa para a próxima entidade
            continue

    # Desenha todas as entidades coletadas neste frame
    for ent in entities:
        overlay.draw_box(ent['x'], ent['y'], ent['w'], ent['h'], ent['health'])

    # Atualiza a tela e controla o FPS
    overlay.display(fps=60)

# Ao sair do loop, limpa os recursos
overlay.cleanup()