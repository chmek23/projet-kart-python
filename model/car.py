import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_BRAKE, CAR_REVERSE, CAR_FRICTION,
    CAR_MAX_STEERING, CAR_STEERING_RETURN, CAR_STEERING_SPEED,
    CAR_WHEELBASE, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, CAR_SCALE,
    CAR_GRIP, CAR_DRIFT_FRICTION
)


class Car:
    """ Classe représentant la voiture d'un joueur.

    Attributs :
    ----------

    - x, y : float
        La position du centre de la voiture, en pixels.
    - respawn_x, respawn_y : float
        La position où la voiture réapparait quand elle sort de la carte.
    - vx, vy : float
        La vitesse de la voiture dans le repère de l'écran, en pixels par frame.
    - drifting : bool
        True si la voiture est en train de déraper.
    - traction : float
        La traction du terrain sous la voiture (entre 0 et 1).
    - angle : float
        L'orientation de la voiture en degrés (0 = vers la droite, sens trigonométrique).
    - color: tuple[int, int, int]
        La couleur de la carrosserie (rouge, vert, bleu).
    - sprite : pygame.Surface
        Le dessin de la voiture, pointant vers la droite.
    - steering : float
        L'angle de braquage des roues avant, en degrés (positif = vers la gauche).
    """

    def __init__(self, start_col: int, start_row: int, color: tuple[int, int, int]):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2     # Position horizontale (en pixels)
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2     # Position verticale (en pixels)
        self.respawn_x = self.x
        self.respawn_y = self.y
        self.respawn_angle = 0.0
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.drifting: bool = False
        self.traction: float = 1.0
        self.angle: float = 0.0
        self.steering: float = 0.0
        self.color = color
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        """ Augmente la vitesse vers l'avant, selon la traction du terrain. """
        v_long, v_lat = self.get_local_speed()
        self.set_local_speed(v_long + CAR_ACCELERATION * self.traction, v_lat)

    def brake(self) -> None:
        """Freine si la voiture avance, sinon la fait reculer doucement."""
        v_long, v_lat = self.get_local_speed()
        if v_long > 0:
            v_long -= CAR_BRAKE * self.traction
        else: 
            v_long -= CAR_REVERSE * self.traction
        self.set_local_speed(v_long, v_lat)

    def update_position(self, terrain) -> None:
        """ Fait pivoter la voiture, gère l'adhérence ou le dérapage, puis la déplace.
        
        Paramètres :
        ----------
        - terrain : RoadTile
            La case sous la voiture, qui donne la traction et les valeurs de dérapage.
        """
        self.traction = terrain.traction

        # Rotation, avec la vitesse vers l'avant
        v_long, v_lat = self.get_local_speed()
        rotation = v_long * math.tan(math.radians(self.steering)) / CAR_WHEELBASE
        self.angle += math.degrees(rotation)
        self.steering *= CAR_STEERING_RETURN

        # La voiture a tourné, mais pas (vx, vy)
        # Dans le nouveau repère de la voiture, une vitesse latérale apparaît.

        v_long, v_lat = self.get_local_speed()

        # Dérapage selon le terrain
        seuil = terrain.seuil_derapage * CAR_GRIP
        if abs(v_lat) <= seuil:
            self.drifting = False
            v_lat = 0.0     # Les pneus adhèrent : pas de glissement
        else: 
            self.drifting = True
            v_lat *= 1 - terrain.frottement_derapage * CAR_DRIFT_FRICTION   # Frottement du sol

        # Frottements de l'air, dans toutes les directions
        # Frottement de roulement, qui dépend du terrain (presque nul sur la glace)
        v_long *= CAR_FRICTION * terrain.roulement
        v_lat *= CAR_FRICTION * terrain.roulement

        # Retour dans le repère de l'ecran, puis déplacement
        self.set_local_speed(v_long, v_lat)
        self.x += self.vx
        self.y += self.vy

    def respawn(self) -> None:
        """
        Replace la voiture à son point de réapparition,
        arrêtée et tournée vers la droite.
        """
        self.x = self.respawn_x
        self.y = self.respawn_y
        self.stop()
        self.drifting = False
        self.angle = self.respawn_angle
        self.steering = 0.0

    def set_respawn_point(self) -> None:
        """ Retient la position et l'orientation actuelles comme point de réapparition. """
        self.respawn_x = self.x
        self.respawn_y = self.y
        self.respawn_angle = self.angle

    def stop(self) -> None:
        """ Arrête complètement la voiture. """
        self.vx = 0.0
        self.vy = 0.0

    def build_sprite(self) -> pygame.Surface:
        """Dessine la voiture de dessus puis redimensionne la voiture en réduisant son image"""
        length, width = CAR_HEIGHT, CAR_WIDTH       # 50 x 30, couchée
        surf = pygame.Surface((length, width), pygame.SRCALPHA)

        # Roues (dessinées en premier : la carosserie passe par dessus)
        for x, y in [(5, 0), (35, 0), (5, width - 6), (35, width - 6)]:
            pygame.draw.rect(surf, (25, 25, 25), (x, y, 10, 6), border_radius=2)

        # Carosserie, à la couleur du joueur
        pygame.draw.rect(surf, self.color, (1, 4, length - 2, width - 8), border_radius=8)
        # Bande blanche au milieu
        pygame.draw.rect(surf, (255, 255, 255), (4, width // 2 - 2, length - 9, 4))
        # Vitre arrière
        pygame.draw.rect(surf, (40, 40, 55), (10, 8, 7, width - 16), border_radius=2)
        # Pare-brise (vers l'avant)
        pygame.draw.rect(surf, (150, 210, 255), (27, 7, 10, width - 14), border_radius = 3)
        # Phares
        pygame.draw.rect(surf, (255, 240, 150), (length - 4, 6, 3, 5), border_radius=1)
        pygame.draw.rect(surf, (255, 240, 150), (length - 4, width - 11, 3, 5), border_radius = 1)

        # On réduit le dessin pour l'adapter à la taille des cases
        small_size = (int(length * CAR_SCALE), int(width * CAR_SCALE))
        return pygame.transform.smoothscale(surf, small_size)    # smoothscale redimensionne une image en lissant les bords

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        rotated = pygame.transform.rotate(self.sprite, self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect

    def turn_left(self) -> None:
        """Braque les roues vers la gauche, sans dépasser le braquage maximal."""
        self.steering = min(self.steering + CAR_STEERING_SPEED, CAR_MAX_STEERING)

    def turn_right(self) -> None:
        """Braque les roues vers la droite, sans dépasser le braquage maximal."""
        self.steering = max(self.steering - CAR_STEERING_SPEED, -CAR_MAX_STEERING)

    def get_local_speed(self) -> tuple[float, float]:
        """ Découpe la vitesse dans le repère de la voiture.
        
        Retourne :
        ----------
        - tuple[float, float]
            La vitesse longitudinale (vers l'avant) et la vitesse latérale (vers la gauche).
        """
        a = math.radians(self.angle)
        v_long = self.vx * math.cos(a) - self.vy * math.sin(a)
        v_lat = -self.vx * math.sin(a) - self.vy * math.cos(a)
        return v_long, v_lat

    def set_local_speed(self, v_long: float, v_lat: float) -> None:
        """ Recalcule vx et vy à partir des vitesses dans le repère de la voiture.
        
        Paramètres :
        ----------
        - v_long : float
            La vitesse vers l'avant de la voiture.
        - v_lat : float
            La vitesse vers la gauche de la voiture.
        """
        a = math.radians(self.angle)
        self.vx = v_long * math.cos(a) - v_lat * math.sin(a)
        self.vy = -v_long * math.sin(a) - v_lat * math.cos(a)

    @property
    def speed(self) -> float:
        """ Vitesse vers l'avant de la voiture (négative en marche arrière)."""
        return self.get_local_speed()[0]

    
