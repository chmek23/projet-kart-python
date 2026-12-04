# Jeu de course 2D

Projet de programmation orientée objet en Python (M1 ROB, Sorbonne Université).
Jeu de course à deux joueurs sur un seul clavier, inspiré de Mario Kart et de Trackmania.

## Membres
- Mehdi Chayek
- Yacine Bouleghlem
- Liam Bazabas-Ducap

## Installation

Il faut Python 3. Le projet utilise `pygame-ce`, une version de pygame qui s'installe
aussi avec Python 3.14.

macOS / Linux :
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows :
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Lancer le jeu

Depuis le dossier du projet, avec l'environnement virtuel activé :
```bash
python3 main.py
```
(`python main.py` sous Windows)

## Commandes

| Action | Joueur 1 | Joueur 2 |
| --- | --- | --- |
| Accélérer | Z ou W | Flèche du haut |
| Freiner / reculer | S | Flèche du bas |
| Tourner à gauche | Q ou A | Flèche de gauche |
| Tourner à droite | D | Flèche de droite |

Menus : flèches haut / bas pour choisir, Entrée pour valider, Échap pour revenir en arrière.
Pendant la course, Échap ramène au choix du circuit.

## Règles du jeu

Le premier joueur qui fait 3 tours gagne. Un tour ne compte que si la voiture est passée
par tous les points de passage (lignes jaunes) avant la ligne d'arrivée (cases blanches).

| Case | Effet |
| --- | --- |
| Route (gris) | Bonne adhérence, difficile de déraper |
| Herbe (vert) | Traction moyenne, dérapage facile |
| Terre (marron) | Traction moyenne, dérapage très facile |
| Glace (bleu clair) | Accélération lente, presque aucun frottement, dérape presque toujours |
| Vide (noir) | La voiture réapparaît à son dernier point de passage, à l'arrêt |
| Mur (béton) | Infranchissable : la voiture recule un peu |
| Champignon | Boost de vitesse ; le champignon réapparaît au bout de 5 secondes |

Les cases « 1 » et « 2 » sont les blocs de départ des deux joueurs. Les voitures se
repoussent quand elles se touchent.

## Organisation du code

Le code suit le patron MVC :

- `model/` : les données et les règles du jeu.
  - `car.py` : la voiture et sa physique (braquage, dérapage, frottements).
  - `road_tile.py` : les cases du circuit (classe mère abstraite `RoadTile` et un terrain par classe fille).
  - `circuit.py` : la grille de cases.
  - `game_model.py` : l'état de la partie (course, points de passage, tours, vainqueur, chocs).
- `view/game_view.py` : l'affichage avec pygame (menus, circuit, voitures, tours, décompte).
- `controller/` : le clavier (`input_handler.py`) et la boucle de jeu (`game_controller.py`).
- `circuits/` : les 3 circuits, sous forme de fichiers texte (une lettre par case).
- `constants.py` : les réglages (taille des cases, physique de la voiture, couleurs).

## Répartition du travail

- **Mehdi Chayek** : voiture et physique (accélération, freinage, marche arrière,
  braquage, dérapage selon le terrain, frottements), deuxième joueur, réapparition,
  dessin de la voiture, chocs entre voitures, dépôt GitHub et README.
- **Yacine Bouleghlem** : terrains (classe mère et classes filles), lecture des circuits
  depuis des fichiers texte, les 3 circuits, menu de choix du circuit, murs, champignons boost.
- **Liam Bazabas-Ducap** : points de passage, ligne d'arrivée, compteur de tours,
  vainqueur, décompte de départ, réapparition au dernier point de passage.

## Utilisation d'outils d'IA

### Mehdi Chayek
J'ai utilisé Claude (Anthropic) comme tuteur tout au long du projet :

- **Traduire / expliquer le sujet** : oui. Explication de l'énoncé, du code de départ
  (architecture MVC, boucle de jeu) et des notions du cours (classes, boucles,
  dictionnaires, @property).
- **Conception** : oui. Découpage du travail en étapes, choix du modèle physique
  (modèle bicyclette pour le braquage, vitesse en vecteur pour le dérapage).
- **Écriture du code** : oui, en partie. L'IA m'a fourni des morceaux de code
  (déplacement avec cos/sin, braquage, dérapage, dessin de la voiture) que j'ai
  intégrés, testés et adaptés. J'ai écrit d'autres parties à partir de ses
  indications (freinage, virages, deuxième joueur, réapparition, touches des joueurs).
  Le dernier jour, l'IA a écrit directement les chocs entre voitures, la réaction aux
  murs, le frottement de roulement de la glace et une réorganisation de `game_model.py`
  (découpage de `update` en plusieurs méthodes, corrections de bugs) ; je les ai testés
  et j'ai choisi ce qu'on gardait.
- **Débogage** : oui. Aide pour lire les messages d'erreur et trouver l'origine des bugs.
- **Commentaires et docstrings** : oui. L'IA a rédigé la plupart des docstrings
  au format du TP 5-6, que j'ai relues et complétées.
- **Diagramme UML** : non (non demandé).

Ce que j'ai fait moi-même : intégrer et tester chaque étape dans le jeu, corriger
les erreurs, régler la conduite (taille de la voiture, adhérence, traction de la
glace, vitesses), gérer le dépôt git et vérifier le code des autres membres.

### Yacine Bouleghlem
*(à compléter par Yacine : traduire / expliquer le sujet, conception, écriture du code,
débogage, commentaires et docstrings, diagramme UML)*

### Liam Bazabas-Ducap
*(à compléter par Liam : traduire / expliquer le sujet, conception, écriture du code,
débogage, commentaires et docstrings, diagramme UML)*
