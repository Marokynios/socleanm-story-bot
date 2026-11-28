# Bot "Story du jour" – @socleanm

Chaque jour à 18h (heure de Paris en hiver, 19h en été), le bot :
1. prend la prochaine photo du dossier `a_poster/` ;
2. la met au format story 1080×1920 (photo entière sur fond flouté, + ton logo/texte si tu veux) ;
3. la publie dans ta story Instagram via l'**API officielle** ;
4. la range dans `postees/`. Si `a_poster/` est vide, il reposte la plus ancienne photo pour qu'il y ait toujours une story.

Tout tourne **gratuitement chez GitHub**. Ton PC peut rester éteint.

> Compte à prévoir : environ 30 à 45 minutes, une seule fois.

---

## Étape 1 – Passer @socleanm en compte Professionnel « Entreprise »

Sur ton téléphone, dans Instagram : **Profil → ☰ → Paramètres → Type de compte et outils → Passer à un compte professionnel → Entreprise**.
⚠️ Choisis **Entreprise**, pas « Créateur » : seule l'option Entreprise permet de publier des stories via l'API.
Le compte doit aussi être **public**.

## Étape 2 – Relier Instagram à une Page Facebook

1. Si tu n'en as pas, crée une Page Facebook « SoClean » sur facebook.com/pages/create.
2. Sur la Page : **Paramètres → Comptes liés → Instagram → Connecter**, puis connecte @socleanm.

## Étape 3 – Créer l'application Meta (gratuit)

1. Va sur **developers.facebook.com**, connecte-toi avec ton Facebook, puis clique sur **Mes apps → Créer une app**.
2. Cas d'usage : **« Gérer les messages et le contenu sur Instagram »** (ou « Autre » → type **Entreprise**).
3. Nom de l'app : par exemple `socleanm-story-bot`.
4. Dans l'app, ajoute le produit **Instagram** (version « API avec connexion Facebook »).
   Ton app reste en mode « Développement ». C'est normal, et ça suffit puisque tu es seul à l'utiliser.

## Étape 4 – Récupérer ton jeton d'accès (qui n'expire pas)

1. Ouvre **developers.facebook.com/tools/explorer** (l'Explorateur de l'API Graph).
2. À droite, choisis ton app, puis dans « Autorisations » ajoute :
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`.
3. Clique sur **Generate Access Token** et accepte (sélectionne bien ta Page et ton Instagram).
4. Copie le jeton, ouvre **developers.facebook.com/tools/debug/accesstoken**, colle-le, clique sur **Déboguer**, puis en bas sur **« Étendre le jeton d'accès »**. Copie ce **nouveau jeton** (valable 60 jours).
5. Retourne dans l'Explorateur, colle ce jeton long dans le champ « Access Token », puis lance cette requête (GET) :
   ```
   me/accounts?fields=name,access_token,instagram_business_account
   ```
6. Dans la réponse, sur la ligne de ta Page :
   - `access_token` → c'est ton **IG_ACCESS_TOKEN** (jeton de Page, il **n'expire pas**) ;
   - `instagram_business_account.id` → c'est ton **IG_USER_ID** (un long nombre).

🔒 Ces deux valeurs sont **secrètes** : ne les envoie à personne (même pas à moi), tu vas les coller directement dans GitHub.

## Étape 5 – Mettre le bot sur GitHub

1. Crée un compte gratuit sur **github.com**.
2. **+ → New repository**, nom `socleanm-story-bot`, visibilité **Public** (obligatoire : Instagram doit pouvoir télécharger l'image ; de toute façon ces photos finissent publiques sur ton Instagram). Clique sur **Create repository**.
3. Clique sur **« uploading an existing file »** et glisse **tout le contenu** du dossier `socleanm-story-bot` (les dossiers `.github`, `bot`, `a_poster`, `postees` et les fichiers). Puis **Commit changes**.
   Vérifie qu'on voit bien le dossier `.github/workflows/story-du-jour.yml` dans le dépôt. S'il manque, fais **Add file → Create new file**, nomme-le `.github/workflows/story-du-jour.yml` et colles-y le contenu du fichier.

## Étape 6 – Ajouter tes secrets

Dans le dépôt : **Settings → Secrets and variables → Actions**.

Onglet **Secrets** → **New repository secret** (deux fois) :
| Nom | Valeur |
|---|---|
| `IG_USER_ID` | l'identifiant de l'étape 4 |
| `IG_ACCESS_TOKEN` | le jeton de Page de l'étape 4 |

Onglet **Variables** (facultatif) :
| Nom | Exemple | Effet |
|---|---|---|
| `TEXTE_STORY` | `SoClean – Résultat du jour ✨` | texte en bas de chaque story (laisser vide = pas de texte) |
| `RECYCLER` | `non` | ne reposte pas d'anciennes photos quand `a_poster/` est vide (par défaut : `oui`) |

Pour ton **logo** : envoie simplement un fichier `logo.png` (fond transparent de préférence) à la racine du dépôt. Il sera ajouté en haut de chaque story.

## Étape 7 – Tester

1. Envoie 1 ou 2 photos dans le dossier `a_poster/` : ouvre le dossier sur GitHub → **Add file → Upload files**.
2. Onglet **Actions** → **Story du jour** → **Run workflow**.
3. Après environ une minute, ça doit être vert ✅ et la story doit apparaître sur @socleanm.
   Si c'est rouge ❌, clique dessus : l'étape « Publier la story » affiche le message d'erreur d'Instagram.

Ensuite, c'est automatique tous les jours. Si un jour ça échoue, GitHub t'envoie un e-mail.

---

## Au quotidien

- **Ajouter des photos** : depuis ton téléphone, ouvre github.com dans le navigateur → ton dépôt → `a_poster` → **Add file → Upload files**. Tu peux en mettre 30 d'un coup, il y en aura une par jour.
- **Choisir l'ordre** : les photos partent par ordre alphabétique (`001.jpg`, `002.jpg`…).
- **Changer l'heure** : modifie la ligne `cron` dans `.github/workflows/story-du-jour.yml` (heure en UTC : `0 17` = 18h à Paris en hiver).
- **Mettre en pause** : onglet **Actions → Story du jour → ⋯ → Disable workflow**.

## Problèmes fréquents

| Message | Solution |
|---|---|
| `Invalid OAuth access token` / code 190 | Jeton erroné ou expiré : refais l'étape 4 (bien prendre le jeton **de Page**, issu du jeton étendu). |
| `Application does not have permission` / code 10 ou 200 | Une autorisation manque à l'étape 4.2, ou le compte n'est pas « Entreprise ». |
| `Only photo or video can be accepted` / image refusée | Vérifie que le dépôt est bien **Public**. |
| Une version de l'API n'est plus supportée | Ajoute une variable `GRAPH_VERSION` (ex. `v27.0`) dans l'onglet Variables de l'étape 6. |

Limite Instagram : 100 publications par 24 h via l'API, donc une story par jour, c'est très large.
