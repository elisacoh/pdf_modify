import fitz  # PyMuPDF pour manipuler les PDF

def draw_x_line(page, x1, y1, x2, y2, color=(0, 0, 0), width=1):
    """
    Trace une ligne horizontale sur la page.
    Args:
        page: Objet de page PDF.
        x1, y1, x2, y2: Coordonnées de la ligne à tracer.
        color: Couleur de la ligne (par défaut noir).
        width: Largeur de la ligne.
    """
    page.draw_line((x1, y1), (x2, y2), color=color, width=width)


def draw_y_line(page, x1, y1, x2, y2, color=(0, 0, 0), width=1):
    """
    Trace une ligne verticale sur la page.
    Args:
        page: Objet de page PDF.
        x1, y1, x2, y2: Coordonnées de la ligne à tracer.
        color: Couleur de la ligne (par défaut noir).
        width: Largeur de la ligne.
    """
    page.draw_line((x1, y1), (x2, y2), color=color, width=width)


def draw_pos(page, x, y, color=(1, 0, 0), size=10):
    """
    Marque une position spécifique avec un "X" pour la visualisation.
    Args:
        page: Objet de page PDF.
        x, y: Coordonnées de la position à marquer.
        color: Couleur de la marque (par défaut rouge).
        size: Taille de la marque.
    """
    # Trace deux lignes en croix pour former un "X" à la position (x, y)
    page.draw_line((x - size, y - size), (x + size, y + size), color=color, width=1)
    page.draw_line((x + size, y - size), (x - size, y + size), color=color, width=1)

def draw_box(page, x1, y1, x2, y2, color=(1, 0, 0), width=1):
    """
    Draws a rectangular box around specified bounds.
    Args:
        page: PDF page object.
        x1, y1: Coordinates of the top-left corner.
        x2, y2: Coordinates of the bottom-right corner.
        color: Color of the box (default red).
        width: Width of the box line.
    """
    # Draw lines to create a box around the specified coordinates
    page.draw_line((x1, y1), (x2, y1), color=color, width=width)  # Top edge
    page.draw_line((x2, y1), (x2, y2), color=color, width=width)  # Right edge
    page.draw_line((x2, y2), (x1, y2), color=color, width=width)  # Bottom edge
    page.draw_line((x1, y2), (x1, y1), color=color, width=width)  # Left edge


def draw_box2(page, top_left, bottom_right, color=(0, 0, 1), width=1):
    """
    Trace un rectangle autour d'une zone définie.
    Args:
        page: Objet de page PDF.
        top_left: Coordonnées du coin supérieur gauche (x, y).
        bottom_right: Coordonnées du coin inférieur droit (x, y).
        color: Couleur de la bordure (par défaut bleu).
        width: Largeur de la bordure.
    """
    # Récupère les coordonnées pour dessiner le rectangle
    x0, y0 = top_left
    x1, y1 = bottom_right

    # Tracer les quatre côtés du rectangle
    page.draw_line((x0, y0), (x1, y0), color=color, width=width)  # Ligne supérieure
    page.draw_line((x0, y1), (x1, y1), color=color, width=width)  # Ligne inférieure
    page.draw_line((x0, y0), (x0, y1), color=color, width=width)  # Ligne gauche
    page.draw_line((x1, y0), (x1, y1), color=color, width=width)  # Ligne droite



def print_pos(position, label="Position"):
    """
    Prints the position coordinates in the terminal with a label.

    Args:
        position: Dictionary with keys 'x0', 'y0', 'x1', 'y1' representing position coordinates.
        label: A label to identify the position in the print statement.
    """
    if isinstance(position, dict):
        print(
            f"{label} - x0: {position.get('x0')}, y0: {position.get('y0')}, x1: {position.get('x1')}, y1: {position.get('y1')}")
    else:
        print(f"{label} - x: {position}")
