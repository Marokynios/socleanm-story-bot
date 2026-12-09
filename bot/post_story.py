"""
Publie une image en story Instagram via l'API officielle (Graph API).

Usage : python bot/post_story.py <URL_PUBLIQUE_DE_L_IMAGE>

Variables d'environnement (a mettre dans les "Secrets" GitHub) :
  IG_USER_ID       identifiant du compte Instagram professionnel
  IG_ACCESS_TOKEN  jeton d'acces (jeton de Page Facebook, n'expire pas)
  GRAPH_VERSION    optionnel, par defaut v26.0
"""
import os
import sys
import time

import requests

VERSION = os.environ.get("GRAPH_VERSION", "v27.0")
API = f"https://graph.facebook.com/{VERSION}"


def erreur(reponse: requests.Response) -> str:
    try:
        e = reponse.json().get("error", {})
        return f"{e.get('message')} (code {e.get('code')}, sous-code {e.get('error_subcode')})"
    except ValueError:
        return reponse.text


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    image_url = sys.argv[1]
    ig_user = os.environ["IG_USER_ID"].strip()
    jeton = os.environ["IG_ACCESS_TOKEN"].strip()

    # 1) Creation du "conteneur" story a partir de l'URL de l'image
    r = requests.post(
        f"{API}/{ig_user}/media",
        data={"image_url": image_url, "media_type": "STORIES", "access_token": jeton},
        timeout=60,
    )
    if not r.ok:
        print("Echec creation de la story :", erreur(r))
        return 1
    conteneur = r.json()["id"]
    print("Conteneur cree :", conteneur)

    # 2) Attente qu'Instagram ait fini de traiter l'image
    for _ in range(30):
        s = requests.get(
            f"{API}/{conteneur}",
            params={"fields": "status_code,status", "access_token": jeton},
            timeout=30,
        )
        statut = s.json().get("status_code") if s.ok else None
        if statut == "FINISHED":
            break
        if statut in {"ERROR", "EXPIRED"}:
            print("Instagram a refuse l'image :", s.json().get("status"))
            return 1
        time.sleep(5)
    else:
        print("Instagram met trop de temps a traiter l'image, abandon.")
        return 1

    # 3) Publication
    # Instagram annonce parfois "FINISHED" un peu trop tot : la publication
    # renvoie alors "Media ID is not available" (code 9007). On patiente et
    # on reessaie plusieurs fois au lieu d'abandonner tout de suite.
    time.sleep(10)
    for essai in range(1, 7):
        p = requests.post(
            f"{API}/{ig_user}/media_publish",
            data={"creation_id": conteneur, "access_token": jeton},
            timeout=60,
        )
        if p.ok:
            print("Story publiee ! id =", p.json().get("id"))
            return 0
        try:
            code = p.json().get("error", {}).get("code")
        except ValueError:
            code = None
        print(f"Essai {essai} : echec publication :", erreur(p))
        if code != 9007 and p.status_code < 500:
            return 1  # vraie erreur (jeton, droits...) : inutile d'insister
        time.sleep(20 * essai)
    print("Instagram n'a jamais accepte la publication, abandon.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
