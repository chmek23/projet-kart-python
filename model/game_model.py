import math

from constants import (
    GRID_COLS, GRID_ROWS, FPS, CAR_COLLISION_DISTANCE, WALL_BOUNCE,
    GameState
)
from model.car import Car
from model.circuit import Circuit
from model.road_tile import Route, Herbe, Terre, Glace, Vide, Mur, Boost


class GameModel:
    """ Classe représentant l'état complet du jeu.

    Attributs :
    ----------
    - state : str
        L'état courant du jeu (MENU, CHOIX_CIRCUIT ou RACING).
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
    - start_positions : list[tuple[int, int]]
        Les cases de départ (colonne, ligne) des joueurs 1 et 2.
    - laps_to_win : int
        Le nombre de tours à faire pour gagner.
    - checkpoints : list[list[tuple[int, int]]]
        Les points de passage du circuit : chacun est une ligne de cases à franchir.
    - finish_line : list[tuple[int, int]]
        Les cases de la ligne d'arrivée.
    - car_laps : list[int]
        Le nombre de tours validés par chaque voiture.
    - car_checkpoints : list[set[int]]
        Les numéros des points de passage franchis par chaque voiture sur le tour en cours.
    - boost_timers : list[int]
        Le nombre d'images de boost restantes pour chaque voiture.
    - ramasses : list[list[int]]
        Les champignons ramassés : [colonne, ligne, images avant de réapparaître].
    - winner : int | None
        Le numéro du joueur gagnant (1 ou 2), None tant que la course continue.
    - countdown_timer : float
        Le temps restant avant le départ, en secondes (décompte 3, 2, 1).
    - go_timer : float
        Le temps pendant lequel "GO !" reste affiché, en secondes.
    - race_started : bool
        True une fois le décompte terminé.
    """

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.circuits = ["circuits/circuit1.txt", "circuits/circuit2.txt", "circuits/circuit3.txt"]
        self.circuit_names = ["Facile", "Moyen", "Difficile"]
        self.selected = 0
        self.start_positions = [(7, 1), (7, 2)]

        # Réglages de la course (points de passage, arrivée, tours)
        self.laps_to_win = 3
        self.checkpoints: list[list[tuple[int, int]]] = []
        self.finish_line: list[tuple[int, int]] = []

        # Suivi de chaque voiture pendant la course
        self.car_laps: list[int] = []
        self.car_checkpoints: list[set[int]] = []
        self.boost_timers: list[int] = []
        self.ramasses: list[list[int]] = []
        self.winner: int | None = None

        self.countdown_timer = 3.0
        self.go_timer = 0.0
        self.race_started = False

    def load_circuit(self, fichier="circuits/circuit1.txt") -> None:
        """ Crée le circuit à partir d'un fichier texte, puis place les voitures.

        Chaque lettre du fichier est une case :
        R = route, H = herbe, T = terre, G = glace, V = vide, M = mur, B = champignon boost.
        """
        terrains = {"R": Route, "H": Herbe, "T": Terre, "G": Glace, "V": Vide, "M": Mur,
                    "B": Boost}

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
        self.finish_line = [(8, 1), (8, 2), (8, 3)]

        # Points de passage de chaque circuit, dans l'ordre du parcours
        if "circuit2" in fichier:
            self.checkpoints = [[(28, 10), (29, 10), (30, 10)],
                                [(14, 17), (15, 17), (16, 17)],
                                [(1, 11), (2, 11), (3, 11)]]
        elif "circuit3" in fichier:
            self.checkpoints = [[(25, 8), (25, 9), (25, 10)],
                                [(13, 20), (13, 21), (13, 22)],
                                [(1, 5), (2, 5), (3, 5)]]
        else:
            self.checkpoints = [[(28, 10), (29, 10), (30, 10)],
                                [(12, 16), (13, 16), (14, 16)],
                                [(1, 10), (2, 10), (3, 10)]]

        self.spawn_car()

    def spawn_car(self) -> None:
        """ Crée les voitures sur leurs cases de départ et remet la course à zéro. """
        couleurs = [(255, 0, 0), (0, 120, 255)]    # Joueur 1 : rouge, joueur 2 : bleu
        self.cars = []
        for (col, row), couleur in zip(self.start_positions, couleurs):
            self.cars.append(Car(col, row, couleur))

        self.car_laps = [0, 0]
        self.car_checkpoints = [set(), set()]
        self.boost_timers = [0, 0]
        self.ramasses = []
        self.winner = None

        self.countdown_timer = 3.0
        self.go_timer = 0.0
        self.race_started = False

    def update(self, dt: float = 1 / FPS) -> None:
        """ Fait avancer la course d'une image : décompte, boosts, déplacement des voitures,
        vide, murs, chocs entre voitures, points de passage et tours.

        Paramètres :
        ----------
        - dt : float
            Le temps écoulé depuis l'image précédente, en secondes (pour le décompte).
        """
        if self.state != GameState.RACING or self.circuit is None:
            return

        if self.winner is not None:
            for car in self.cars:
                car.stop()
            return

        # Décompte avant le départ : les voitures restent immobiles
        if not self.race_started:
            self.countdown_timer -= dt
            if self.countdown_timer <= 0:
                self.countdown_timer = 0.0
                self.race_started = True
                self.go_timer = 0.7
            for car in self.cars:
                car.stop()
            return

        if self.go_timer > 0:
            self.go_timer = max(0.0, self.go_timer - dt)

        self.update_mushrooms()

        for i in range(len(self.cars)):
            car = self.cars[i]
            if self.boost_timers[i] > 0:    # Boost en cours : la voiture garde une grande vitesse
                self.boost_timers[i] -= 1
                v_long, v_lat = car.get_local_speed()
                car.set_local_speed(5.5, v_lat)

            terrain = self.circuit.get_tile_at_pixel(car.x, car.y)  # La case sous la voiture
            ancien_x, ancien_y = car.x, car.y
            car.update_position(terrain)
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)

            # Hors de la carte ou sur du vide : réapparition au dernier point de passage
            if tile is None or isinstance(tile, Vide):
                car.respawn()
                self.boost_timers[i] = 0
                continue

            if isinstance(tile, Mur):    # Contre un mur : la voiture glisse le long et rebondit
                self.bounce_off_wall(car, ancien_x, ancien_y)
                self.boost_timers[i] = 0
                continue

            if isinstance(tile, Boost):    # Champignon ramassé : boost d'une demi-seconde
                self.boost_timers[i] = FPS // 2
                self.circuit.grid[tile.row][tile.col] = Route(tile.col, tile.row)
                self.ramasses.append([tile.col, tile.row, 5 * FPS])

            if self.check_race_progress(i, car, (tile.col, tile.row)):
                return

        self.collide_cars()

    def update_mushrooms(self) -> None:
        """ Fait réapparaître les champignons ramassés au bout de 5 secondes. """
        encore = []
        for champignon in self.ramasses:
            champignon[2] -= 1
            if champignon[2] == 0:
                col, row = champignon[0], champignon[1]
                self.circuit.grid[row][col] = Boost(col, row)
            else:
                encore.append(champignon)
        self.ramasses = encore

    def check_race_progress(self, i: int, car: Car, case: tuple[int, int]) -> bool:
        """ Enregistre les points de passage franchis et compte les tours.

        Paramètres :
        ----------
        - i : int
            L'indice de la voiture dans self.cars.
        - car : Car
            La voiture qui vient de se déplacer.
        - case : tuple[int, int]
            La case (colonne, ligne) sous la voiture.

        Retourne :
        ----------
        - bool
            True si cette voiture vient de gagner la course.
        """
        # Point de passage franchi : on le note, et il devient le point de réapparition
        for cp_idx in range(len(self.checkpoints)):
            if case in self.checkpoints[cp_idx]:
                self.car_checkpoints[i].add(cp_idx)
                car.set_respawn_point()

        # Ligne d'arrivée après tous les points de passage : un tour de plus
        if case in self.finish_line:
            if len(self.car_checkpoints[i]) == len(self.checkpoints):
                self.car_laps[i] += 1
                self.car_checkpoints[i].clear()
                if self.car_laps[i] >= self.laps_to_win and self.winner is None:
                    self.winner = i + 1
                    return True
        return False

    def is_wall(self, px: float, py: float) -> bool:
        """ Indique si le point (px, py) se trouve sur un mur. """
        return isinstance(self.circuit.get_tile_at_pixel(px, py), Mur)

    def bounce_off_wall(self, car: Car, ancien_x: float, ancien_y: float) -> None:
        """ Empêche la voiture d'entrer dans un mur : elle est replacée à sa position
        précédente et recule un peu, d'autant plus qu'elle arrivait vite. Comme elle
        garde un peu de vitesse, le joueur peut braquer pour se dégager.

        Paramètres :
        ----------
        - car : Car
            La voiture qui vient de toucher un mur.
        - ancien_x, ancien_y : float
            La position de la voiture avant son déplacement.
        """
        car.x, car.y = ancien_x, ancien_y
        v_long, v_lat = car.get_local_speed()
        car.set_local_speed(-v_long * WALL_BOUNCE, 0.0)

    def collide_cars(self) -> None:
        """ Gère les chocs entre voitures : elles se repoussent et échangent leur vitesse
        dans la direction du choc (choc élastique entre deux voitures de même masse).
        """
        for i in range(len(self.cars)):
            for j in range(i + 1, len(self.cars)):
                a, b = self.cars[i], self.cars[j]
                dx, dy = b.x - a.x, b.y - a.y
                distance = math.hypot(dx, dy)
                if distance == 0 or distance >= CAR_COLLISION_DISTANCE:
                    continue

                # Direction du choc, de a vers b
                nx, ny = dx / distance, dy / distance

                # On sépare les voitures pour qu'elles ne se chevauchent plus
                # (sans jamais pousser une voiture dans un mur)
                recouvrement = CAR_COLLISION_DISTANCE - distance
                for voiture, sens in ((a, -1), (b, 1)):
                    nouveau_x = voiture.x + sens * nx * recouvrement / 2
                    nouveau_y = voiture.y + sens * ny * recouvrement / 2
                    if not self.is_wall(nouveau_x, nouveau_y):
                        voiture.x, voiture.y = nouveau_x, nouveau_y

                # Vitesse de chaque voiture dans la direction du choc
                va = a.vx * nx + a.vy * ny
                vb = b.vx * nx + b.vy * ny
                if va - vb > 0:    # Elles se rapprochent : elles échangent ces vitesses
                    echange = va - vb
                    a.vx -= echange * nx
                    a.vy -= echange * ny
                    b.vx += echange * nx
                    b.vy += echange * ny
