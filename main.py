import fitz
import os
import cv2
import numpy as np
from helper import *

PDF_IN1 = "C:/Users/elisa/Desktop/pdf_samples/drawings/430701221  REV-3_BL Light Ring Inner PIPE.pdf"
PDF_IN2 = "C:/Users/elisa/Desktop/pdf_samples/drawings/GG-1-31055-60-01-03.pdf"
PDF_OUT = "C:/Users/elisa/Desktop/pdf_samples/drawings/drawings_modified"
KEYWORD_LIST = ['UNLESS', 'LENGTH', 'BEFORE', 'FILE NAME', 'GENERAL',  'DESIGN',
                 'DESIGNED', 'DRAWER', 'DESIGN', 'DRAWN','NAME', 'DATE', 'TITLE', 'DWG', 'DWG NO.']



def load_pdf(pdf_path):
    if os.path.exists(pdf_path):
        return fitz.open(pdf_path)
    else:
        print(f"Erreur: Le fichier PDF '{pdf_path}' n'a pas été trouvé.")
        return None

def setup_path (input_pdf_path, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    output_pdf_filename = f"modified_{os.path.basename(input_pdf_path)}"
    output_pdf_path = os.path.join(output_dir, output_pdf_filename)

    return output_pdf_path

def save_pdf(doc, output_pdf_path):
    doc.save(output_pdf_path)
    print(f"PDF modifié sauvegardé à l'emplacement: {output_pdf_path}")

def pdf_to_img(pdf_file):
    pix = pdf_file.get_pixmap()

    # Convertit le Pixmap en tableau numpy compatible avec OpenCV
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape((pix.height, pix.width, pix.n))

    return img

def find_bound(keyword_positions, min_x, max_x, min_y, max_y, dir ="left"):
    selected_position = None

    for positions in keyword_positions.values():
        for pos in positions:
            # Vérification des limites de position
            if min_x <= pos['x0'] <= max_x and min_y <= pos['y0'] <= max_y:
                if dir == "left":
                    if selected_position is None or pos['x0'] < selected_position['x0']:
                        selected_position = pos
                elif dir == "right":
                    if selected_position is None or pos['x1'] > selected_position['x1']:
                        selected_position = pos
                elif dir == "upper":
                    if selected_position is None or pos['y0'] < selected_position['y0']:
                        selected_position = pos
                elif dir == "lower":
                    if selected_position is None or pos['y1'] > selected_position['y1']:
                        selected_position = pos

    return selected_position

def find_x_line(img, y_pos, margin, x_bound = None, y_bound = None):
    y_start = max(0, int(y_pos + margin if margin < 0 else y_pos))
    y_end = min(img.shape[0], int(y_pos if margin < 0 else y_pos + margin))
    roi = img[y_start:y_end, :]  # Région d'intérêt (ROI)

    # Conversion en niveau de gris et détection des bords
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)

    # Détection des lignes horizontales avec Hough
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=100, maxLineGap=10)
    if lines is not None:
        for line in lines:
            for x1, y1, x2, y2 in line:
                if y1 == y2 and (x_bound is None or x_bound[0] <= x1 <= x_bound[1]):
                    return x1, y_start + y1, x2, y_start + y2  # Retourne la ligne ajustée

    return None

def find_x_lines(img, y_pos, margin, x_bound=None, y_bound=None):
    """
    Recherche toutes les lignes horizontales proches d'une position y donnée.
    Args:
        img: Image de la page PDF.
        y_pos: Position Y de départ.
        margin: Marge autour de y_pos pour la recherche.
        x_bound: Limites en X [left_bound, right_bound].
        y_bound: Limites en Y [upper_bound, lower_bound].
    Returns:
        Liste des lignes horizontales détectées.
    """
    y_start = max(0, int(y_pos + margin if margin < 0 else y_pos))
    y_end = min(img.shape[0], int(y_pos if margin < 0 else y_pos + margin))
    roi = img[y_start:y_end, :]  # Region Of Interest (ROI)

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)

    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=100, maxLineGap=10)
    detected_lines = []
    if lines is not None:
        for line in lines:
            for x1, y1, x2, y2 in line:
                if y1 == y2 and (x_bound is None or x_bound[0] <= x1 <= x_bound[1]):
                    detected_lines.append((x1, y_start + y1, x2, y_start + y2))

    return detected_lines

def find_y_lines(img, x_pos, margin, x_bound=None, y_bound=None):
    """
    Recherche toutes les lignes verticales proches d'une position x donnée.
    Args:
        img: Image de la page PDF.
        x_pos: Position X de départ.
        margin: Marge autour de x_pos pour la recherche.
        x_bound: Limites en X [left_bound, right_bound].
        y_bound: Limites en Y [upper_bound, lower_bound].
    Returns:
        Liste des lignes verticales détectées.
    """
    x_start = max(0, int(x_pos + margin if margin < 0 else x_pos))
    x_end = min(img.shape[1], int(x_pos if margin < 0 else x_pos + margin))
    roi = img[:, x_start:x_end]  # Region Of Interest (ROI)

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)

    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=100, maxLineGap=10)
    detected_lines = []
    if lines is not None:
        for line in lines:
            for x1, y1, x2, y2 in line:
                if x1 == x2 and (y_bound is None or y_bound[0] <= y1 <= y_bound[1]):
                    detected_lines.append((x_start + x1, y1, x_start + x2, y2))

    return detected_lines



def find_y_line(img, x_pos, margin, x_bound = None, y_bound = None):
    x_start = max(0, int(x_pos + margin if margin < 0 else x_pos))
    x_end = min(img.shape[1], int(x_pos if margin < 0 else x_pos + margin))
    roi = img[:, x_start:x_end]  # Région d'intérêt (ROI)

    # Conversion en niveau de gris et détection des bords
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)

    # Détection des lignes verticales avec Hough
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=100, maxLineGap=10)
    if lines is not None:
        for line in lines:
            for x1, y1, x2, y2 in line:
                if x1 == x2 and (y_bound is None or y_bound[0] <= y1 <= y_bound[1]):
                    return x_start + x1, y1, x_start + x2, y2  # Retourne la ligne ajustée

    return None

def find_bounds_in_bottom_right(keyword_positions, page):
    """
    Trouve les limites d'un carré en bas à droite en fonction des positions des mots-clés.
    """
    # Obtenir les dimensions de la page
    page_rect = page.rect
    min_x = page_rect.width / 2  # Moitié droite
    min_y = page_rect.height / 2  # Moitié inférieure

    bounds = {
        'left': None,
        'right': None,
        'upper': None,
        'lower': None
    }

    for positions in keyword_positions.values():
        for pos in positions:
            # Debug: Print all positions being checked
            print(f"Checking position: {pos}")

            if pos['x0'] >= min_x and pos['y0'] >= min_y:  # Bottom-right check
                # Debug: Mark position visually on the page
                draw_pos(page, pos['x0'], pos['y0'], color=(0, 1, 0), size=10)

                # Update bounds
                if bounds['left'] is None or pos['x0'] < bounds['left']:
                    bounds['left'] = pos['x0']
                if bounds['right'] is None or pos['x1'] > bounds['right']:
                    bounds['right'] = pos['x1']
                if bounds['upper'] is None or pos['y0'] < bounds['upper']:
                    bounds['upper'] = pos['y0']
                if bounds['lower'] is None or pos['y1'] > bounds['lower']:
                    bounds['lower'] = pos['y1']

    # Debug: Print calculated bounds
    print(f"Final bounds: {bounds}")
    return bounds


def find_keywords_position(doc, keyword_list):
    """
    Finds the positions of specified keywords in the PDF document.

    Args:
        doc: The loaded PDF document object.
        keyword_list: List of keywords to search for in the document.

    Returns:
        A dictionary where keys are keywords and values are lists of dictionaries containing keyword positions
        (e.g., {'x0': left, 'y0': top, 'x1': right, 'y1': bottom}).
    """
    keyword_positions = {keyword: [] for keyword in keyword_list}

    for page_num, page in enumerate(doc):
        text_instances = page.get_text("words")  # Get all words and their bounding boxes on the page

        for word in text_instances:
            x0, y0, x1, y1, text = word[:5]
            for keyword in keyword_list:
                # Check for the keyword (case-insensitive)
                if text.strip().upper() == keyword.upper():
                    position = {'page_num': page_num, 'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1}
                    keyword_positions[keyword].append(position)

    return keyword_positions

def detect_box_with_lines(img, page):
    """
    Detecte une box en bas à droite en utilisant les lignes détectées.
    Args:
        img: Image de la page PDF.
        page: Page PDF pour le dessin des lignes.
    Returns:
        Dictionary contenant les bornes de la box détectée.
    """
    bounds = {
        'left': None,
        'right': None,
        'upper': None,
        'lower': None
    }

    # Détecter les lignes verticales et horizontales
    vertical_lines = find_y_lines(img, x_pos=img.shape[1] // 2, margin=100)
    horizontal_lines = find_x_lines(img, y_pos=img.shape[0] // 2, margin=100)

    # Vérifier et assigner les lignes détectées
    if vertical_lines:
        bounds['left'] = vertical_lines[0][0]  # x1 de la première ligne verticale détectée
    else:
        print("Aucune ligne verticale détectée pour la limite gauche.")

    if horizontal_lines:
        bounds['upper'] = horizontal_lines[0][1]  # y1 de la première ligne horizontale détectée
    else:
        print("Aucune ligne horizontale détectée pour la limite supérieure.")

    # Supposons que les autres bornes (droite et inférieure) soient définies par les dernières lignes détectées
    if vertical_lines:
        bounds['right'] = vertical_lines[-1][0]  # x1 de la dernière ligne verticale détectée
    if horizontal_lines:
        bounds['lower'] = horizontal_lines[-1][1]  # y1 de la dernière ligne horizontale détectée

    return bounds

def generate_color(index):
    """
    Génère une couleur unique basée sur un index.
    Args:
        index: Index de la ligne (entier).
    Returns:
        Tuple (R, G, B) où chaque composante est dans [0, 1].
    """
    colors = [
        (1, 0, 0),  # Rouge
        (0, 1, 0),  # Vert
        (0, 0, 1),  # Bleu
        (1, 1, 0),  # Jaune
        (1, 0, 1),  # Magenta
        (0, 1, 1)   # Cyan
    ]
    return colors[index % len(colors)]  # Cycle à travers les couleurs

def draw_detected_lines(page, lines, orientation="horizontal"):
    """
    Trace les lignes détectées sur la page PDF avec des couleurs uniques.
    Args:
        page: La page PDF sur laquelle tracer les lignes.
        lines: Liste des lignes détectées.
        orientation: "horizontal" ou "vertical".
    """
    for i, line in enumerate(lines):
        color = generate_color(i)
        if orientation == "horizontal":
            x1, y1, x2, y2 = line
            draw_x_line(page, x1, y1, x2, y2, color=color, width=1)
        elif orientation == "vertical":
            x1, y1, x2, y2 = line
            draw_y_line(page, x1, y1, x2, y2, color=color, width=1)

    print(f"{len(lines)} lignes {orientation} détectées et tracées.")


def main():
    # Chemins du fichier PDF et du répertoire de sortie
    input_pdf_path = PDF_IN2
    output_dir = PDF_OUT

    # Charger le PDF et configurer le chemin de sortie
    doc = load_pdf(input_pdf_path)
    if not doc:
        return

    output_pdf_path = setup_path(input_pdf_path, output_dir)

    # Trouver les positions des mots-clés
    keyword_positions = find_keywords_position(doc, KEYWORD_LIST)

    # Trouver les bornes du carré en bas à droite
    # bounds = find_bounds_in_bottom_right(keyword_positions, doc[0])


    # Convertir la première page du PDF en image
    img = pdf_to_img(doc[0])
    bounds = detect_box_with_lines(img, doc[0])

    if bounds['left'] and bounds['upper']:
        draw_pos(doc[0], bounds.get('left'), bounds.get('upper'))
    else:
        print("Les limites supérieure ou gauche n'ont pas été détectées correctement.")

    draw_pos(doc[0], bounds.get('left'), bounds.get('upper'))

    # Détecter et tracer les lignes horizontales
    horizontal_lines = find_x_lines(img, y_pos=bounds['upper'], margin=20)
    draw_detected_lines(doc[0], horizontal_lines, orientation="horizontal")

    # Détecter et tracer les lignes verticales
    vertical_lines = find_y_lines(img, x_pos=bounds['left'], margin=20, y_bound=[bounds['upper'], bounds['lower']])
    draw_detected_lines(doc[0], vertical_lines, orientation="vertical")

    # Détecter la ligne verticale à gauche de la limite gauche
    if bounds.get('left') is not None:
        left_bound_line = find_y_line(
            img,
            x_pos=bounds['left'],
            margin=-20,  # Adjust margin as needed
            y_bound=[bounds['upper'], bounds['lower']]  # Ensure within y-bounds
        )

        # Vérifier et dessiner la ligne détectée
        if left_bound_line:
            x1, y1, x2, y2 = left_bound_line
            draw_y_line(doc[0], x1, y1, x2, y2, color=(1, 0, 0), width=2)
        else:
            print("Aucune ligne verticale trouvée à gauche de la limite gauche.")

    # Sauvegarder le document modifié
    save_pdf(doc, output_pdf_path)
    doc.close()


if __name__ == '__main__':
    main()


