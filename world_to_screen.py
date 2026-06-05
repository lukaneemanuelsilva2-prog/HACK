import numpy as np

def world_to_screen(viewmatrix, world_pos, window_size):
    """
    Converte uma posição 3D do mundo para coordenadas 2D na tela.

    Parâmetros:
        viewmatrix (list or tuple): Matriz de visualização (16 floats, row-major).
        world_pos (tuple/list): Coordenadas (x, y, z) no mundo.
        window_size (tuple): Dimensões da janela (largura, altura).

    Retorno:
        tuple: Coordenadas (x, y) na tela em pixels.
               Retorna (0, 0) se o ponto estiver atrás da câmera (w <= 0.001).
    """
    # Converte a lista de 16 floats em uma matriz 4x4 (row-major -> row-major)
    mat = np.array(viewmatrix, dtype=np.float32).reshape((4, 4))

    # Cria um vetor homogêneo 4D a partir da posição 3D (x, y, z, 1.0)
    pos_h = np.array([world_pos[0], world_pos[1], world_pos[2], 1.0], dtype=np.float32)

    # Aplica a transformação: clip_space = mat * pos_h
    clip_space = mat @ pos_h  # produto escalar de matriz por vetor

    # Extrai as coordenadas homogêneas (x, y, z, w)
    x, y, _, w = clip_space

    # Verifica se o ponto está dentro do campo de visão (frustum) e não atrás da câmera
    if w > 0.001:
        # Normaliza as coordenadas para o espaço NDC (Normalized Device Coordinates)
        ndc_x = x / w
        ndc_y = y / w

        # Obtém a largura e altura da janela
        width, height = window_size

        # Converte NDC para coordenadas de tela (pixels)
        # Nota: o eixo Y é invertido (NDC: -1 em cima, +1 embaixo; tela: 0 em cima)
        screen_x = (width / 2) * (1.0 + ndc_x)
        screen_y = (height / 2) * (1.0 - ndc_y)

        return (screen_x, screen_y)

    # Se w <= 0.001, o ponto está atrás da câmera ou muito distante
    return (0, 0)