WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 32
GRID_COLS = 32
GRID_ROWS = 24

CAR_ACCELERATION = 0.1
CAR_BRAKE = 0.3             # Freinage : 3 fois plus fort que l'accélération
CAR_REVERSE = 0.05          # Marche arrière : Plus lente que la marche avant
CAR_FRICTION = 0.995        # Frottement de l'air : part de la vitesse gardée à chaque image
CAR_WIDTH = 30
CAR_HEIGHT = 50
CAR_SCALE = 0.7             # La voiture est dessinée en 50x30 puis réduite (~ 35x21 px)
CAR_STEERING_SPEED = 4      # Degrés de braquage ajoutés par frame quand on tient la touche
CAR_MAX_STEERING = 15       # Braquage maximal des roues, en degrés
CAR_STEERING_RETURN = 0.8   # Les roues reviennent vers le centre quand on lâche (x0.8 par frame)
CAR_WHEELBASE = 25          # Distance entre les essieux, en pixels
CAR_GRIP = 0.15             # Glissement max (px/frame) tenu par les pneus.
CAR_DRIFT_FRICTION = 0.15   # Force du frottement du sol pendant un dérapage
CAR_COLLISION_DISTANCE = 24  # Distance (px) entre deux voitures qui se touchent
WALL_BOUNCE = 0.3           # Part de la vitesse renvoyée quand une voiture rebondit sur un mur


class GameState:
    """ Classe regroupant les états possibles du jeu.

    Attributs :
    ----------
    - MENU : str
        Le menu principal est affiché.
    - CHOIX_CIRCUIT : str
        L'écran de choix du circuit est affiché.
    - RACING : str
        Une course est en cours.
    """
    MENU = "menu"
    CHOIX_CIRCUIT = "choix_circuit"
    RACING = "racing"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

