from constants import (
    GRID_COLS, GRID_ROWS, TILE_SIZE, FPS,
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
        self.winner = None
        
        # Réglages de la course (points de passage, arrivée, tours)
        self.laps_to_win = 3
        self.checkpoints: list[tuple[int, int]] = []
        self.finish_line: list[tuple[int, int]] = []

        # Suivi par voiture : tours validés et checkpoints franchis sur le tour en cours
        self.car_laps: [0, 0]
        self.car_checkpoints: list[set[tuple[int, int]]] = []

        self.last_respawn = [
            (7, 1, 0),
            (7, 2, 0),
        ]
        
        self.countdown_timer = 3.0
        self.go_timer = 0.0
        self.race_started = False

    def load_circuit(self, fichier="circuits/circuit1.txt") -> None:
        """ Crée le circuit à partir d'un fichier texte, puis place les voitures.

        Chaque lettre du fichier est un terrain :
        R = route, H = herbe, T = terre, G = glace, V = vide, M = mur.
        """
        terrains = {"R": Route, "H": Herbe, "T": Terre, "G": Glace, "V": Vide, "M": Mur, "B": Boost}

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
        
        check11 = [(28, 10), (29, 10), (30, 10)]
        check12 = [(12, 16), (13, 16), (14, 16)]
        check13 = [(1, 10), (2, 10), (3, 10)]

        check21 = [(28, 10), (29, 10), (30, 10)]
        check22 = [(14, 17), (15, 17), (16, 17)]
        check23 = [(1, 11), (2, 11), (3, 11)]

        check31 = [(25, 8), (25, 9), (25, 10)]
        check32 = [(13, 20), (13, 21), (13, 22)]
        check33 = [(1, 5), (2, 5), (3, 5)] 
        
        self.checkpoints = [check11, check12, check13]
        
        if "circuit2" in fichier :
            self.checkpoints = [check21, check22, check23]

        elif "circuit3" in fichier :
            self.checkpoints = [check31, check32, check33]

        self.winner = None
        
        self.spawn_car()

    def spawn_car(self) -> None:
        """ Crée les voitures des deux joueurs à leur position de départ. """
        self.cars = [
            Car(7, 1, (255, 0, 0)),     # Joueur 1 : rouge
            Car(7, 2, (0, 120, 255)),   # Joueur 2 : bleu
        ]
        
        self.car_laps = [0, 0]
        self.car_checkpoints = [set(), set()]
        self.boost_timers = [0, 0]   # Images de boost restantes pour chaque voiture
        self.ramasses = []           # Champignons ramassés : [col, row, images avant de réapparaître]

        self.last_respawn = []

        self.countdown_timer = 3.0
        self.go_timer = 0.0
        self.race_started = False
        
        for car in self.cars:
            start_col = getattr(car, "start_col", 7)
            start_row = getattr(car, "start_row", 1)
            start_angle = getattr(car, "angle", 0)
            self.last_respawn.append((start_col, start_row, start_angle))

    def update(self, dt = 1/60) -> None:
        """ Déplace chaque voiture, et la fait réapparaître si elle tombe dans le vide
        ou sort de la carte, et la bloque si elle touche un mur."""
        if self.state != GameState.RACING or self.circuit is None:
            return
            
        if self.winner is not None :
            for car in self.cars :
                car.stop()
            return

        if not self.race_started :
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
                # Les champignons ramassés réapparaissent au bout de 5 secondes
        encore = []
        for champignon in self.ramasses:
            champignon[2] -= 1
            if champignon[2] == 0:
                col, row = champignon[0], champignon[1]
                self.circuit.grid[row][col] = Boost(col, row)
            else:
                encore.append(champignon)
        self.ramasses = encore    
        for i in range(len(self.cars)) :
            car = self.cars[i]
            if self.boost_timers[i] > 0:    # Boost en cours : la voiture garde une grande vitesse
                self.boost_timers[i] -= 1
                v_long, v_lat = car.get_local_speed()
                car.set_local_speed(5.5, v_lat)
            terrain = self.circuit.get_tile_at_pixel(car.x, car.y)  # La case sous la voiture
            ancien_x, ancien_y = car.x, car.y
            car.update_position(terrain)
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            
            # Hors de la carte ou sur du vide : réapparition à l'arrêt au dernier checkpoint
            # Hors de la carte ou sur du vide : réapparition à l'arrêt au dernier checkpoint
            if tile is None or isinstance(tile, Vide):
                if i < len(self.last_respawn):
                    respawn_col, respawn_row, respawn_angle = self.last_respawn[i]
                else:
                    respawn_col, respawn_row, respawn_angle = (7, 1, 0)

                car.x = respawn_col * TILE_SIZE + TILE_SIZE / 2
                car.y = respawn_row * TILE_SIZE + TILE_SIZE / 2
                if hasattr(car, "angle"):
                    car.angle = respawn_angle
                car.stop()
                self.boost_timers[i] = 0   # Le boost s'arrête dans le vide
                if hasattr(car, "drifting"):
                    car.drifting = False
                continue    # La voiture est replacée : rien d'autre à vérifier
                
            elif isinstance(tile, Mur):    # Contre un mur : la voiture reste à sa place
                car.x, car.y = ancien_x, ancien_y
                car.stop()
                self.boost_timers[i] = 0   # Le boost s'arrête contre un mur
            elif isinstance(tile, Boost):    # Champignon ramassé : boost de 1,5 seconde
                self.boost_timers[i] = FPS // 2
                self.circuit.grid[tile.row][tile.col] = Route(tile.col, tile.row)
                self.ramasses.append([tile.col, tile.row, 5 * FPS])
            case = (tile.col, tile.row)
            
            # Si la voiture passe sur un point de passage, on l'enregistre
            for cp_idx in range(len(self.checkpoints)) :
                ligne_cp = self.checkpoints[cp_idx]
                if case in ligne_cp :
                    self.car_checkpoints[i].add(cp_idx)
                    self.last_respawn[i] = (case[0], case[1], getattr(car, "angle", 0))
                    
            # Si elle passe sur la ligne d'arrivée après tous les points de passage : +1 tour
            if case in self.finish_line:
                if len(self.car_checkpoints[i]) == len(self.checkpoints):
                    self.car_laps[i] = self.car_laps[i] + 1
                    self.car_checkpoints[i].clear()
                    
                    if self.car_laps[i] >= self.laps_to_win and self.winner is None :
                        self.winner = i + 1
                        return
