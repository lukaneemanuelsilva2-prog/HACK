import pygame
import win32api
import win32con
import win32gui

class Overlay:
    """
    Overlay transparente que desenha apenas contornos (outlines) elegantes.
    """

    def __init__(self, color_key=(0, 1, 1), border_radius=5, outline_thickness=2):
        pygame.init()
        self.transparent_color = color_key
        self.border_radius = border_radius
        self.thickness = outline_thickness

        self.width = win32api.GetSystemMetrics(win32con.SM_CXSCREEN)
        self.height = win32api.GetSystemMetrics(win32con.SM_CYSCREEN)

        self.screen = pygame.display.set_mode((self.width, self.height), pygame.NOFRAME)
        pygame.display.set_caption("ESP Outline")

        info = pygame.display.get_wm_info()
        self.hwnd = info['window']
        self._setup_overlay()

        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 12, bold=True)

    def _setup_overlay(self):
        ex_style = win32gui.GetWindowLong(self.hwnd, win32con.GWL_EXSTYLE)
        new_style = ex_style | win32con.WS_EX_LAYERED | win32con.WS_EX_TRANSPARENT
        win32gui.SetWindowLong(self.hwnd, win32con.GWL_EXSTYLE, new_style)
        win32gui.SetWindowPos(
            self.hwnd, win32con.HWND_TOPMOST,
            0, 0, 0, 0,
            win32con.SWP_NOMOVE | win32con.SWP_NOSIZE
        )
        win32gui.SetLayeredWindowAttributes(
            self.hwnd,
            win32api.RGB(*self.transparent_color),
            0,
            win32con.LWA_COLORKEY
        )

    def refresh(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        self.screen.fill(self.transparent_color)
        return True

    def _health_color(self, health):
        """Retorna a cor baseada na saúde (verde -> amarelo -> vermelho)."""
        if health is None:
            return (0, 255, 0)  # verde padrão
        health = max(0, min(health, 100))
        if health > 50:
            ratio = (health - 50) / 50.0
            r = int(255 * (1 - ratio))
            g = 255
            b = 0
        else:
            ratio = health / 50.0
            r = 255
            g = int(255 * ratio)
            b = 0
        return (r, g, b)

    def draw_box(self, x, y, w, h, health=None, color=None):
        """
        Desenha apenas o contorno do retângulo.
        Se health for fornecido, a cor é calculada automaticamente.
        Se color for fornecido, usa essa cor (sobrescreve health).
        """
        # Determina a cor
        if color is not None:
            final_color = color
        else:
            final_color = self._health_color(health)

        rect = pygame.Rect(int(x), int(y), int(w), int(h))

        # Desenha uma borda preta fina por fora para destacar (opcional)
        # Aumenta ligeiramente o retângulo para a borda de contorno
        outline_rect = rect.inflate(self.thickness*2, self.thickness*2)
        pygame.draw.rect(self.screen, (0, 0, 0), outline_rect, self.thickness, border_radius=self.border_radius)

        # Desenha a borda colorida principal
        pygame.draw.rect(self.screen, final_color, rect, self.thickness, border_radius=self.border_radius)

    def draw_text(self, text, x, y, color=(255, 255, 255)):
        surf = self.font.render(text, True, color)
        self.screen.blit(surf, (int(x), int(y)))

    def draw_entities(self, entities):
        for ent in entities:
            # Prioriza 'color' se existir, senão usa 'health'
            self.draw_box(
                ent['x'], ent['y'], ent['w'], ent['h'],
                health=ent.get('health'),
                color=ent.get('color')
            )
            # Opcional: desenha texto com a vida
            if 'health' in ent:
                self.draw_text(f"{ent['health']} HP", ent['x'], ent['y'] - 15)

    def display(self, fps=60):
        pygame.display.update()
        self.clock.tick(fps)

    def cleanup(self):
        pygame.quit()