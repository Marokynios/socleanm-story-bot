"""
Choisit la prochaine photo a poster et la met au format story (1080x1920).

- Prend la plus ancienne photo du dossier `a_poster/` (ordre alphabetique,
  donc tu peux nommer tes fichiers 001.jpg, 002.jpg... pour choisir l'ordre).
- Si `a_poster/` est vide et que RECYCLER=oui, reprend la photo deja postee
  il y a le plus longtemps (pour qu'il y ait une story tous les jours).
- Cree l'image finale dans `stories/AAAA-MM-JJ.jpg`.
- Deplace la photo d'origine dans `postees/`.
- Ecrit le chemin de l'image finale dans GITHUB_OUTPUT (cle `story`).
"""
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

try:  # photos iPhone (.heic)
    from pillow_heif import register_heif_opener

    register_heif_opener()
except ImportError:
    pass

RACINE = Path(__file__).resolve().parent.parent
A_POSTER = RACINE / "a_poster"
POSTEES = RACINE / "postees"
STORIES = RACINE / "stories"
LOGO = RACINE / "logo.png"  # optionnel : si le fichier existe, il est ajoute
ETAT = POSTEES / "etat.json"

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
LARGEUR, HAUTEUR = 1080, 1920

TEXTE = os.environ.get("TEXTE_STORY", "").strip()
RECYCLER = os.environ.get("RECYCLER", "oui").strip().lower() in {"oui", "yes", "true", "1"}


def lire_etat() -> dict:
    if ETAT.exists():
        return json.loads(ETAT.read_text(encoding="utf-8"))
    return {}


def lister(dossier: Path) -> list[Path]:
    if not dossier.exists():
        return []
    return sorted(
        p for p in dossier.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS
    )


def choisir_photo() -> tuple[Path, bool]:
    """Retourne (photo, est_un_recyclage)."""
    nouvelles = lister(A_POSTER)
    if nouvelles:
        return nouvelles[0], False
    if RECYCLER:
        # La date de derniere publication est memorisee dans etat.json
        # (git ne conserve pas les dates des fichiers).
        etat = lire_etat()
        anciennes = sorted(lister(POSTEES), key=lambda p: (etat.get(p.name, ""), p.name))
        if anciennes:
            return anciennes[0], True
    return None, False


def format_story(chemin: Path) -> Image.Image:
    photo = ImageOps.exif_transpose(Image.open(chemin)).convert("RGB")

    # Fond : la photo agrandie pour remplir l'ecran, floutee et assombrie.
    fond = ImageOps.fit(photo, (LARGEUR, HAUTEUR), Image.LANCZOS)
    fond = fond.filter(ImageFilter.GaussianBlur(40))
    fond = Image.blend(fond, Image.new("RGB", fond.size, (0, 0, 0)), 0.35)

    # Devant : la photo entiere, sans rognage, centree.
    devant = ImageOps.contain(photo, (LARGEUR, HAUTEUR), Image.LANCZOS)
    x = (LARGEUR - devant.width) // 2
    y = (HAUTEUR - devant.height) // 2
    fond.paste(devant, (x, y))

    if LOGO.exists():
        logo = Image.open(LOGO).convert("RGBA")
        logo = ImageOps.contain(logo, (300, 300), Image.LANCZOS)
        fond.paste(logo, ((LARGEUR - logo.width) // 2, 140), logo)

    if TEXTE:
        dessin = ImageDraw.Draw(fond)
        police = charger_police(64)
        boite = dessin.textbbox((0, 0), TEXTE, font=police)
        lt, ht = boite[2] - boite[0], boite[3] - boite[1]
        tx, ty = (LARGEUR - lt) // 2, HAUTEUR - 320
        marge = 30
        dessin.rounded_rectangle(
            (tx - marge, ty - marge, tx + lt + marge, ty + ht + marge + 10),
            radius=25,
            fill=(0, 0, 0),
        )
        dessin.text((tx, ty - boite[1]), TEXTE, font=police, fill=(255, 255, 255))

    return fond


def charger_police(taille: int):
    for nom in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ):
        if Path(nom).exists():
            return ImageFont.truetype(nom, taille)
    return ImageFont.load_default(size=taille)


def main() -> int:
    photo, recyclage = choisir_photo()
    if photo is None:
        print("Aucune photo dans a_poster/ (et rien a recycler). Pas de story aujourd'hui.")
        return 0

    print(f"Photo choisie : {photo.name}" + (" (recyclage)" if recyclage else ""))
    story = format_story(photo)

    STORIES.mkdir(exist_ok=True)
    # Menage : on ne garde que les 7 dernieres stories generees.
    for vieille in sorted(STORIES.glob("*.jpg"))[:-6]:
        vieille.unlink()
    jour =datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d")
    sortie = STORIES / f"{jour}.jpg"
    story.save(sortie, "JPEG", quality=90)
    print(f"Story creee : {sortie.relative_to(RACINE)}")

    POSTEES.mkdir(exist_ok=True)
    if not recyclage:
        shutil.move(str(photo), str(POSTEES / photo.name))
    etat = lire_etat()
    etat[photo.name] = jour
    ETAT.write_text(json.dumps(etat, indent=2, ensure_ascii=False), encoding="utf-8")

    sortie_gh = os.environ.get("GITHUB_OUTPUT")
    if sortie_gh:
        with open(sortie_gh, "a", encoding="utf-8") as f:
            f.write(f"story={sortie.relative_to(RACINE).as_posix()}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
