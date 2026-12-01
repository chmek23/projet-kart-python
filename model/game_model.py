from constants import GameState, GRID_ROWS, GRID_COLS
from model.car import Car
from model.circuit import Circuit
from model.road_tile import Route, Herbe, Terre, Glace, Vide, Mur


class GameModel:
    """ Classe représentant l'état complet du jeu.

    Attributs :
    ----------
    - state : str
        L'état courant du jeu (MENU, CHOIX_CIRCUIT ou RACING)
    - circuit : Circuit | None
        Le circuit de la course, None tant qu'aucune course n'est lancée.
    - cars : list[Car]
        Les voitures des joueurs (la première est celle du joueur 1).
    - circuits : list[str]
        Les fichiers des circuits proposés dans le menu (facile, moyen, difficile).
    - circuit_names : list[str]
        Le nom affiché dans le menu pour chaque circuit, dans le même ordre que circuits.
    - selected : int
        L'indice du circuit sélectionné dans le menu.
    """

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.circuits = ["circuits/circuit1.txt", "circuits/circuit2.txt", "circuits/circuit3.txt"]
        self.circuit_names = ["Facile", "Moyen", "Difficile"]
        self.selected = 0

    def load_circuit(self, fichier="circuits/circuit1.txt") -> None:
        """ Crée le circuit à partir d'un fichier texte, puis place les voitures.

        Chaque lettre du fichier est un terrain :
        R = route, H = herbe, T = terre, G = glace, V = vide, M = mur.
        """
        terrains = {"R": Route, "H": Herbe, "T": Terre, "G": Glace, "V": Vide, "M": Mur}

        with open(fichier) as f:
            lignes = f.readlines()

        grid = []
        for row_idx in range(GRID_ROWS):
            ligne = []
            for col_idx in range(GRID_COLS):
                lettre = lignes[row_idx][col_idx]
                ligne.append(terrains[lettre](col_idx, row_idx))
            grid.append(ligne)

        self.circuit = Circuit(grid=grid)
        self.spawn_car()

    def spawn_car(self) -> None:
        """ Crée les voitures des deux joueurs à leur position de départ. """
        self.cars = [
            Car(7, 1, (255, 0, 0)),     # Joueur 1 : rouge
            Car(7, 2, (0, 120, 255)),   # Joueur 2 : bleu
        ]

    def update(self) -> None:
        """ Déplace chaque voiture, et la fait réapparaître si elle tombe dans le vide
        ou sort de la carte, et la bloque si elle touche un mur."""
        if self.state != GameState.RACING or self.circuit is None:
            return

        for car in self.cars:
            terrain = self.circuit.get_tile_at_pixel(car.x, car.y)  # La case sous la voiture
            ancien_x, ancien_y = car.x, car.y
            car.update_position(terrain)
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            if tile is None or isinstance(tile, Vide):    # Hors de la carte ou sur du vide
                car.respawn()
            elif isinstance(tile, Mur):    # Contre un mur : la voiture reste à sa place
                car.x, car.y = ancien_x, ancien_y
                car.stop()
