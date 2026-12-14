<div align="center">

<img src="docs/images/logo.gif" alt="Logo TamagoChat : Minou, le chat en pixel art, se promène de gauche à droite" width="400">

# TamagoChat

**Un chat tamagotchi en pixel art qui vit sur votre bureau.**

[![Dernière version](https://img.shields.io/github/v/tag/Distrib-ps/TamagoChat?label=version)](https://github.com/Distrib-ps/TamagoChat/tags)
![Plateformes](https://img.shields.io/badge/plateformes-Windows%20%7C%20macOS-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

[Installer](#installation) · [Utiliser](#utilisation) · [Développer](#développement) · [Publier](#publier-une-version) · [Serveur](#serveur-optionnel)

</div>

---

Minou se promène au-dessus de la barre des tâches (Windows) ou du Dock (macOS). On le caresse, on le
nourrit, il parle, chasse les mouches, fait sa toilette, s'étire, éternue, court après sa queue, louche
sur une coccinelle, fait des tours en vaisseau souris, pilote un mini vaisseau télécommandé et pique des crises de folie. On l'habille comme on veut : chapeau, lunettes,
nœud papillon ou écharpe, pull. En décembre, un mode Noël le met en fête : tenue de père Noël, de
renne ou de lutin, averses de neige, traîneau du père Noël qui lui lâche des cadeaux (pelotes de toutes tailles, peluche souris
qu'il poursuit et serre contre lui... dans les proportions qu'on choisit), compte à rebours, menu et bulle décorés. Avec le serveur optionnel, on peut aussi lui envoyer des messages et
des bêtises à distance depuis une page web.

## Fonctionnalités

<table>
  <tr>
    <td width="33%" valign="top">
      <img src="docs/images/chasse.png" alt="Le chat repère une mouche"><br>
      <b>Chasseur</b><br>
      <sub>Des mouches apparaissent de temps en temps : il les traque et bondit pour les gober.</sub>
    </td>
    <td width="33%" valign="top">
      <img src="docs/images/joueur.png" alt="Le chat poursuit sa pelote"><br>
      <b>Joueur</b><br>
      <sub>Pelote, crises de folie, grands sauts : il court partout, d'un écran à l'autre.</sub>
    </td>
    <td width="33%" valign="top">
      <img src="docs/images/caresse.png" alt="Le chat ronronne sous les caresses"><br>
      <b>Câlin</b><br>
      <sub>Un clic pour le caresser ; il réagit, et finit par réclamer un peu d'espace.</sub>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <img src="docs/images/repas.png" alt="Le chat mange dans sa gamelle"><br>
      <b>Gourmand</b><br>
      <sub>Il faut le nourrir et lui donner à boire, sinon il le fait savoir.</sub>
    </td>
    <td width="33%" valign="top">
      <img src="docs/images/sieste.png" alt="Le chat fait la sieste"><br>
      <b>Dormeur</b><br>
      <sub>Quand il est fatigué, il fait une sieste pour recharger son énergie.</sub>
    </td>
    <td width="33%" valign="top">
      <img src="docs/images/etat.png" alt="La fenêtre d'état avec ses quatre jauges"><br>
      <b>Tamagotchi</b><br>
      <sub>Satiété, hydratation, bonheur et énergie baissent avec le temps. Il ne meurt jamais, il devient juste grognon.</sub>
    </td>
  </tr>
</table>

- **Bavard** : des phrases pour chaque situation (faim, sieste, matin…), toutes modifiables
- **À distance** : messages, soins, bêtises et réglages depuis une page admin protégée
- **Mises à jour automatiques et signées** : un chat n'installe qu'une version signée par votre clé
- **Windows 10 / 11 et macOS**, un ou plusieurs écrans

## Installation

Téléchargez la dernière version sur la page [Releases](https://github.com/Distrib-ps/TamagoChat/releases/latest).

| Système | Fichier | Installation |
|---|---|---|
| Windows | `TamagoChat-x.y.z.exe` | Lancer le fichier, rien à installer |
| macOS | `TamagoChat-x.y.z-mac.zip` | Décompresser, glisser `TamagoChat` dans **Applications**, puis voir ci-dessous |

Le chat se met ensuite à jour tout seul.

**Première ouverture sur Mac.** L'app n'est pas signée par Apple, donc macOS la bloque une première
fois : cliquez sur **OK**, ouvrez **Réglages Système › Confidentialité et sécurité**, cliquez sur
**Ouvrir quand même** en bas de la page, puis relancez l'app. Ou, dans un terminal :
`xattr -dr com.apple.quarantine /Applications/TamagoChat.app`.

> Les versions Mac antérieures à la 1.6.1 n'arrivent pas à joindre le serveur (certificat HTTPS
> refusé) : elles ne reçoivent ni messages ni mises à jour. Installez une fois la dernière version à
> la main, les suivantes arriveront ensuite toutes seules.

## Utilisation

| Action | Effet |
|---|---|
| Clic gauche | Caresser |
| Glisser | Déplacer (on peut le lancer, il retombe) |
| Clic droit (ctrl+clic sur Mac) | Menu : manger, boire, jouer (pelote ou peluche souris), tour en vaisseau souris, vaisseau télécommandé, sieste, folie, mouches, réactions, état, renommer, phrases, garde-robe, options |
| Clic sur une mouche | L'écraser (il n'aime pas qu'on lui vole son goûter) |

Les options permettent de régler la promenade, la fréquence des phrases, la vitesse des besoins
(faim, soif...), le mode FOU, les mouches,
le premier plan, la taille et le lancement au démarrage.

La sauvegarde (`save.json`) et le journal d'erreurs (`erreurs.log`) se trouvent dans
`%APPDATA%\ChatTamagotchi` (Windows) ou `~/Library/Application Support/ChatTamagotchi` (macOS).

## Développement

Prérequis : Python 3.10+ de [python.org](https://www.python.org/downloads/), sans autre dépendance.

```bash
python3 chat.pyw       # macOS
python chat.pyw        # Windows (ou double-clic sur chat.pyw)

python -m unittest discover -s tests    # tests
```

> [!NOTE]
> Sur macOS, utilisez bien le Python de python.org : celui de Homebrew embarque Tk 9, qui n'affiche pas
> les fenêtres transparentes.

Sans `local_config.py`, le chat fonctionne entièrement hors ligne. Pour le relier à un serveur, copiez
`local_config.example.py` en `local_config.py` et remplissez-le (adresse du serveur et clé publique
de signature : rien de secret ; à la compilation, GitHub Actions le génère depuis ses secrets).

Le serveur et sa page admin se testent aussi en local, avec des chats de démo :

```bash
cd web && npm install && npm run dev    # Node.js 22+ : API + page admin, mot de passe « admin »
```

Voir [web/README.md](web/README.md) (le front) et [server/README.md](server/README.md) (l'API :
fonctionnement, configuration, mise à jour du VPS).

<details>
<summary><b>Organisation du code</b></summary>

```
chat.pyw                 lanceur (Windows et macOS)
tamagochat/
├── app.py               fenêtre, boucle principale, souris, écrans, sauvegarde
├── behavior.py          comportement autonome : jauges, paroles, décisions, états
├── actions.py           soins, jeux et pouvoirs envoyés depuis la page admin
├── hunt.py, fly.py      chasse aux mouches
├── reactions.py         toilette, étirement, atchoum, course après sa queue, coccinelle
├── accessories.py       garde-robe : chapeaux, lunettes, cou, pulls (dessinés pour chaque pose)
├── christmas.py         mode Noël : tenues, averses de neige, traîneau, cadeaux, phrases, menu et bulle
├── render.py            dessin en pixel art (sprites.py)
├── bubble.py            bulle de dialogue
├── menu.py              contenu du menu du clic droit
├── popup_menu.py        dessin du menu (theme.py : couleurs et tailles, icons.py : icônes)
├── dialogs.py           fenêtres annexes
├── remote.py            lien avec le serveur et mises à jour signées
├── config.py            réglages, chemins
├── phrases.py           phrases par situation
├── storage.py           sauvegarde et journal d'erreurs
├── ed25519.py           signatures Ed25519 en Python pur
└── desktop/             tout ce qui dépend du système, même interface
    ├── windows.py
    └── macos.py
tests/                   tests unitaires
server/                  API aiohttp + SQLite (voir server/README.md)
web/                     page admin : front Preact + Vite de l'API (voir web/README.md)
```

</details>

## Publier une version

Le bouton **Mises à jour** de la page admin (en haut à droite) affiche la version publiée, les changements pas encore déployés et le
numéro de la prochaine version, puis lance la publication en un clic. On peut aussi la lancer depuis
l'onglet *Actions* de GitHub (workflow « Publier une version »).

Le numéro est calculé par [semantic-release](https://semantic-release.org) à partir des messages de
commit ([Conventional Commits](https://www.conventionalcommits.org/fr/)) :

| Commit | Exemple | Version |
|---|---|---|
| `fix:` | `fix: le chat ne tombe plus de l'écran` | 1.1.2 → 1.1.3 |
| `feat:` | `feat: nouvelle bêtise « danse »` | 1.1.2 → 1.2.0 |
| `feat!:` | `feat!: nouveau format de sauvegarde` | 1.1.2 → 2.0.0 |
| `chore:`, `docs:`, `refactor:`… | `docs: corrige une faute` | aucune |

```mermaid
flowchart LR
    A[Page admin] --> B[GitHub Actions]
    B --> C[Tests]
    C --> D[Compilation Windows + macOS]
    D --> E[Signature Ed25519]
    E --> F[Serveur]
    F --> G[Chats mis à jour]
    E --> H[Release GitHub + CHANGELOG]
```

Compter environ 5 minutes ; les chats connectés se mettent à jour dans la minute qui suit.

## Serveur (optionnel)

Un petit serveur Linux (un VPS suffit, ~40 Mo de RAM) avec nginx apporte :

- **la page admin** `https://<serveur>/admin`, protégée par mot de passe : messages, soins, bêtises
  (folie XXL, nuée de mouches, grand saut, chute du ciel, changement d'écran, chasse à la souris,
  vaisseau souris, vaisseau télécommandé, cache-cache), réactions (toilette, étirement, atchoum, course après sa queue, loucher), réglages,
  garde-robe, jauges, phrases et réponses des amis ;
- **la distribution des mises à jour**, toujours vérifiées par leur signature.

Chaque propriétaire garde la main dans les options de son chat (messages à distance, mises à jour
automatiques, réglages à distance) et peut répondre via clic droit › « Envoyer un message… ».

<details>
<summary><b>1. Créer la clé de signature</b></summary>

```bash
python3 -c "import secrets; from tamagochat import ed25519; s = secrets.token_bytes(32); print('SIGNING_KEY   =', s.hex()); print('UPDATE_PUBKEY =', ed25519.public_key(s).hex())"
```

Conservez `SIGNING_KEY` en lieu sûr : sans elle, impossible de publier une mise à jour.

> [!IMPORTANT]
> Une clé existe déjà (`~/.minou/signing.key`, dans le secret GitHub `SIGNING_KEY`) : ne la régénérez
> pas, les chats déjà installés ne font confiance qu'à elle.

</details>

<details>
<summary><b>2. Installer le serveur (Ubuntu / Debian)</b></summary>

Sans nom de domaine, [sslip.io](https://sslip.io) en fournit un à partir de l'IP : `1.2.3.4` → `1-2-3-4.sslip.io`.

Compilez la page admin sur votre ordinateur (`cd web && npm ci && npm run build`), copiez le projet
sur la machine (au moins `server/`, `web/dist` et `tamagochat/ed25519.py`), placez-vous dans `server/`, puis remplacez `MON-DOMAINE` et `MOT-DE-PASSE` :

```bash
sudo apt install -y python3-venv nginx certbot
sudo useradd --system --home /opt/minou-server --shell /usr/sbin/nologin minou
sudo mkdir -p /opt/minou-server /var/www/minou-acme
sudo cp -r server.py tamagochat_server requirements.txt ../tamagochat/ed25519.py /opt/minou-server/
sudo cp -r ../web/dist /opt/minou-server/web
sudo cp deploy/minou-server.service /etc/systemd/system/
sed 's/TON-DOMAINE/MON-DOMAINE/g' deploy/nginx-minou.conf | sudo tee /etc/nginx/sites-available/minou > /dev/null

cd /opt/minou-server
sudo python3 -m venv venv
sudo venv/bin/pip install -r requirements.txt
sudo chown -R minou:minou /opt/minou-server
sudo -u minou venv/bin/python server.py set-password 'MOT-DE-PASSE'

# service (écoute uniquement en local, sur 127.0.0.1:8090)
sudo systemctl daemon-reload && sudo systemctl enable --now minou-server

# nginx en HTTP, certificat Let's Encrypt, puis HTTPS
sudo ln -s /etc/nginx/sites-available/minou /etc/nginx/sites-enabled/minou
sudo nginx -t && sudo systemctl reload nginx
sudo certbot certonly --webroot -w /var/www/minou-acme -d MON-DOMAINE --deploy-hook "systemctl reload nginx"
sudo sed -i 's/^#SSL#//' /etc/nginx/sites-available/minou
sudo nginx -t && sudo systemctl reload nginx
```

La page `https://MON-DOMAINE/admin` est alors accessible. Les données sont dans
`/opt/minou-server/minou.db`. Relancer `set-password` change le mot de passe et déconnecte les sessions.

**Mise à jour du serveur** : sauvegarde, copie, vérification (`server.py check`) puis redémarrage,
voir [server/README.md](server/README.md#mettre-à-jour-le-serveur-sur-le-vps).

</details>

<details>
<summary><b>3. Activer la publication depuis GitHub</b></summary>

GitHub n'a aucun accès SSH au serveur : il envoie chaque version à `/api/release` avec un jeton dédié,
et le serveur revérifie la signature avant de la publier.

1. Sur le serveur, activer le déploiement (la commande affiche un jeton) :
   ```bash
   cd /opt/minou-server && sudo -u minou venv/bin/python server.py setup-deploy PROPRIETAIRE/DEPOT CLE_PUBLIQUE
   ```
2. Dans le dépôt GitHub, *Settings › Environments*, créer l'environnement `release` et limiter ses
   *Deployment branches* à `main` (un workflow lancé depuis une autre branche n'aura pas les secrets).
   Y ajouter les secrets, et la variable dans *Settings › Secrets and variables › Actions* :

   | Type | Nom | Valeur |
   |---|---|---|
   | Secret (environnement `release`) | `SIGNING_KEY` | la clé privée (étape 1) |
   | Secret (environnement `release`) | `SERVER_URL` | ex. `https://1-2-3-4.sslip.io` |
   | Secret (environnement `release`) | `DEPLOY_TOKEN` | le jeton affiché ci-dessus |
   | Variable (dépôt) | `UPDATE_PUBKEY` | la clé publique (étape 1) |

3. Créer un token GitHub *fine-grained* limité au dépôt (Actions : lecture/écriture, Contents : lecture)
   et le coller dans la fenêtre **Mises à jour** de la page admin.

> [!WARNING]
> La clé de signature est stockée dans les secrets GitHub : protégez le compte propriétaire du dépôt
> (double authentification), car il permet de publier une mise à jour. Protégez aussi `main`
> (modifications par pull request validée) : quiconque peut y modifier le workflow peut utiliser la clé.

semantic-release commite le numéro de version et le `CHANGELOG.md` sur `main`. Si `main` est protégée,
il pousse avec une clé de déploiement (secret `RELEASE_DEPLOY_KEY` de l'environnement `release`,
clé ajoutée au dépôt avec droit d'écriture) autorisée à contourner la règle de protection.

</details>

## Licence

Distribué sous licence MIT. Voir [LICENSE](LICENSE).
