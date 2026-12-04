import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel


class GameView:
    """ Classe qui dessine l'état du modèle à l'écran, sans jamais le modifier.

    Attributs :
    ----------
    - screen : pygame.Surface
        La fenêtre dans laquelle on dessine.
    - font : pygame.font.Font
        La police utilisée pour les textes.
    - countdown_font : pygame.font.Font
        La grande police du décompte de départ.
    """

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.countdown_font = pygame.font.SysFont("Arial", 72, bold=True)

    def draw(self, model: GameModel) -> None:
        """ Dessine l'écran qui correspond à l'état du jeu (menu ou course).

        Paramètres :
        ----------
        - model : GameModel
            L'état du jeu à afficher.
        """
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu("Jeu de course 2D", ["JOUER (Entrée)", "QUITTER (Échap)"], 0)
        elif model.state == GameState.CHOIX_CIRCUIT:
            self._draw_menu("Choisis un circuit", model.circuit_names, model.selected)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, titre, options, selected) -> None:
        """ Dessine un menu : un titre et un bouton par option, le bouton sélectionné en jaune.
        Sert pour le menu principal et pour le choix du circuit.

        Paramètres :
        ----------
        - titre : str
            Le titre affiché en haut.
        - options : list[str]
            Le texte de chaque bouton.
        - selected : int
            L'indice du bouton sélectionné.
        """
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(titre, True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        for i, label in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            if i == selected:
                couleur = COLOR_ACCENT
            else:
                couleur = COLOR_TEXT
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, couleur, rect, 2, border_radius=8)
            text_surf = self.font.render(label, True, couleur)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        """ Dessine la course : les cases du circuit, puis les voitures par-dessus.

        Paramètres :
        ----------
        - model : GameModel
            L'état du jeu à afficher.
        """
        if model.circuit is None:
            return

        for row_idx, row in enumerate(model.circuit.grid):
            row = model.circuit.grid[row_idx]
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(
                    sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))
                
        for col, row in model.finish_line :
            rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(self.screen, (255, 255, 255), rect, 4)

        for ligne_cp in model.checkpoints:
            if len(ligne_cp) >= 2:
                premier = ligne_cp[0]
                dernier = ligne_cp[-1]
                x1 = premier[0] * TILE_SIZE + TILE_SIZE // 2
                y1 = premier[1] * TILE_SIZE + TILE_SIZE // 2
                x2 = dernier[0] * TILE_SIZE + TILE_SIZE // 2
                y2 = dernier[1] * TILE_SIZE + TILE_SIZE // 2
                pygame.draw.line(self.screen, (255, 220, 0), (x1, y1), (x2, y2), 5)

            for col, row in ligne_cp:
                rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(self.screen, (255, 220, 0), rect, 2)

        # Blocs de départ : une case encadrée avec le numéro du joueur
        for numero, (col, row) in enumerate(model.start_positions, start=1):
            rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
            surf_num = self.font.render(str(numero), True, (255, 255, 255))
            self.screen.blit(surf_num, surf_num.get_rect(center=rect.center))

        for car in model.cars:
            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)
        
        for i in range(len(model.car_laps)):
            tours = model.car_laps[i]
            texte = "J" + str(i + 1) + " : Tour " + str(tours) + "/" + str(model.laps_to_win)
            surf_hud = self.font.render(texte, True, COLOR_TEXT)
            self.screen.blit(surf_hud, (16, 12 + i * 32))

        if model.winner is not None:
            msg = "Joueur " + str(model.winner) + " a gagne !"
            box = pygame.Rect(WINDOW_WIDTH // 2 - 190, WINDOW_HEIGHT // 2 - 40, 380, 80)
            pygame.draw.rect(self.screen, COLOR_PANEL, box, border_radius=10)
            pygame.draw.rect(self.screen, COLOR_ACCENT, box, 3, border_radius=10)
            surf_win = self.font.render(msg, True, COLOR_ACCENT)
            self.screen.blit(surf_win, surf_win.get_rect(center=box.center))

        label_depart = None
        if not model.race_started:
            label_depart = str(max(1, int(model.countdown_timer) + 1))
        elif model.go_timer > 0:
            label_depart = "GO !"

        if label_depart is not None:
            surf_cd = self.countdown_font.render(label_depart, True, COLOR_ACCENT)
            rect_cd = surf_cd.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40))
            self.screen.blit(surf_cd, rect_cd)
