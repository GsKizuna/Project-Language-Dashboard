<div align="center">

# Project Language Dashboard
### Tableau de bord local pour analyser les technologies utilisées dans vos projets

Un dashboard **local, multilingue et autonome** qui détecte les projets présents sur plusieurs disques ou dans plusieurs dossiers, analyse les langages et assets reconnus, conserve les résultats avec SQLite et surveille les changements en arrière-plan.

[![GitHub Release](https://img.shields.io/github/v/release/GsKizuna/Project-Language-Dashboard?style=for-the-badge&logo=github&color=7c3aed)](https://github.com/GsKizuna/Project-Language-Dashboard/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-111827?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/Cache-SQLite-0f766e?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-Compatible-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Unreal Engine](https://img.shields.io/badge/Unreal%20Engine-Assets-313131?style=for-the-badge&logo=unrealengine&logoColor=white)](https://www.unrealengine.com/)
[![License](https://img.shields.io/badge/License-MPL--2.0-orange?style=for-the-badge)](./LICENSE)

**Documentation :** **Français** · [English](./README.en.md) · [Español](./README.es.md) · [Deutsch](./README.de.md)

</div>

---

## Présentation

**Project Language Dashboard** donne une vue d'ensemble rapide des technologies utilisées dans vos projets locaux.

Chaque dossier situé directement dans chaque source configurée est traité comme un projet. Le dashboard analyse les fichiers reconnus, calcule leur répartition selon leur taille, conserve les résultats dans SQLite et surveille ensuite les modifications afin de ne réanalyser que les projets concernés.

Le projet fonctionne sous **Windows**, **Linux**, **macOS**, avec **Docker**, ou derrière **XAMPP / WAMP / Apache**.

---

## Aperçu


<p align="center">
  <img src="docs/images/dashboard-projects.png" alt="Project Language Dashboard" width="100%">
</p>


### Analyse en arrière-plan

<p align="center">
  <img src="docs/images/dashboard-scan.png" alt="Analyse en cours" width="100%">
</p>

### Détails Unreal Engine

<p align="center">
  <img src="docs/images/dashboard-unreal-details.png" alt="Détails Unreal Engine" width="100%">
</p>

---

## Fonctionnalités principales

- Détection automatique des projets
- Cache local SQLite
- Surveillance des changements avec watchdog
- Réanalyse du projet modifié uniquement
- Recherche et tri
- Couleurs distinctes par langage
- Interface multilingue via `lang/*.json`
- Windows standalone avec Waitress
- Démarrage automatique Windows
- Support XAMPP / WAMP / Apache
- Support Docker avec montage des projets en lecture seule
- Logs rotatifs
- Détection Gs++, JSON, INI, CFG, GSC / GSCC
- Analyse détaillée des assets Unreal Engine

---

## Gestion des sources et des groupes

- **Sources** : ajoutez, modifiez, activez, désactivez ou retirez plusieurs disques ou dossiers. L'enregistrement déclenche une analyse. Utilisez le filtre par source et lancez une analyse globale ou individuelle. Les sources accessibles et actives sont surveillées ; relancez une analyse après reconnexion d'un disque. Le cache des sources désactivées ou temporairement inaccessibles est conservé ; les sources désactivées ne sont pas affichées.
- **Détection** : chaque sous-dossier direct est un projet. Un dossier ignoré par une source peut être ajouté comme source indépendante. Les chemins identifient les projets, ce qui permet les noms identiques sur différents disques et évite les doublons de chemin.
- **Groupes** : ouvrez `/admin` pour créer, modifier ou supprimer des groupes, choisir leur couleur de fond et leur ordre, ou les masquer. Affectez des projets manuellement ou ajoutez plusieurs préfixes de **nom** (pas de chemin), sans distinction de casse. Un projet peut appartenir à plusieurs groupes ; les statistiques sont calculées par groupe et le compteur global ne compte chaque projet qu'une fois. Les projets sans groupe sont affichés séparément.
- **Mise à niveau** : arrêtez le serveur, sauvegardez SQLite, remplacez les fichiers et redémarrez. La racine et les affectations existantes sont reprises automatiquement. Si le navigateur conserve une ancienne interface, videz son cache et forcez l'actualisation.
- **Docker** : une seule source, définie par `PROJECTS_ROOT`, reste disponible ; la configuration des sources dans l'interface est désactivée. La page d'administration n'est pas un système d'authentification : ne publiez pas le service sur un réseau non fiable sans protection externe.

---

## Personnalisation des projets et exclusions

Dans `/admin`, sélectionnez un projet pour modifier son nom d'affichage et sa description, ou restaurer son nom d'origine. Les dossiers physiques ne sont pas renommés. Importez, prévisualisez, enregistrez ou supprimez séparément une bannière et une icône (PNG, JPEG ou WebP, 5 Mio maximum par image). Les médias sont convertis en WebP et conservés dans SQLite avec les métadonnées, indépendamment des analyses. La migration est automatique ; sauvegardez la base avant la mise à jour.

Dans `dashboard-config.json`, la section `scanner` contient `root_ignored_prefixes`, `root_ignored_names` et `ignored_dir_names`. Les exclusions générales s'appliquent également à la racine de chaque source. Les listes personnalisées remplacent les valeurs par défaut correspondantes ; ajoutez `.vs` si vous souhaitez exclure les dossiers Visual Studio. Les extensions et noms de fichiers reconnus restent définis dans le scanner.

Après une mise à jour Windows, installez les dépendances dans l'environnement virtuel existant avec `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`, puis redémarrez le service. Pillow est requis pour les médias.

## Modes d'utilisation

| Mode | Adresse typique |
|---|---|
| Windows standalone | `http://127.0.0.1:5050/` |
| Windows port 80 | `http://dashboard/` |
| XAMPP / WAMP / Apache | `http://dashboard/` |
| Docker | `http://localhost:5050/` |
| Linux / macOS | `http://127.0.0.1:5050/` |

---

## Installation rapide — Windows

Prérequis : **Python 3.10+**

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
run-dashboard-5050.bat
```

Ouvrir :

```text
http://127.0.0.1:5050/
```

À la première utilisation, cliquer sur **Configurer les sources** puis ajouter les disques ou dossiers contenant directement les projets.

---

## Adresse locale `http://dashboard/`

Installer le nom local en exécutant en administrateur :

```bat
install-hostname.bat
```

Si le port 80 est libre :

```bat
run-dashboard-http80.bat
```

Sinon, conserver Waitress sur `127.0.0.1:5050` et utiliser le reverse proxy Apache fourni dans :

```text
apache/dashboard-vhost.conf
```

Documentation :

- [`apache/README-XAMPP-WAMP.md`](apache/README-XAMPP-WAMP.md)
- [`apache/README-OTHER-PROXIES.md`](apache/README-OTHER-PROXIES.md)

---

## Démarrage automatique Windows

```bat
install-startup.bat
```

Le script propose le mode `5050` pour Apache/XAMPP/WAMP ou le mode `80` standalone.

Pour supprimer la tâche :

```bat
uninstall-startup.bat
```

---

## Docker

Par défaut :

```yaml
volumes:
  - ./projects:/projects:ro
  - ./data:/data
```

Exemple Windows pour scanner `D:` :

```yaml
volumes:
  - "D:/:/projects:ro"
  - ./data:/data
```

Démarrer :

```bash
docker compose up -d --build
```

Puis ouvrir `http://localhost:5050/`.

Dans Docker, `/projects` est défini par `PROJECTS_ROOT` et le bouton de configuration des sources est masqué.

---

## Détection des langages et formats

Le scanner reconnaît de nombreux langages courants : Python, JavaScript, TypeScript, PHP, C/C++, C#, Java, Kotlin, Go, Rust, Ruby, Swift, Dart, Lua, Shell, PowerShell, SQL, HTML, CSS, XML et d'autres.

Formats supplémentaires :

| Extensions | Catégorie |
|---|---|
| `.json` | JSON |
| `.ini` | INI |
| `.cfg` | CFG |
| `.gsc`, `.gscc` | GSC |
| `.HGs++`, `.HGsPP`, `.HeaderGsPlusPlus`, `.Gs++`, `.GsPP`, `.GsPlusPlus` | Gs++ |
| `.umap`, `.uasset` | Unreal Engine Assets |

La détection des extensions est insensible à la casse.

---

## Unreal Engine

L'analyse combine :

1. signatures et noms de classes du package ;
2. conventions de nommage comme `BP_`, `WBP_`, `MI_`, `T_`, `SM_`, `SK_` ;
3. organisation des dossiers ;
4. lecture binaire bornée pour les assets non résolus.

Les catégories incluent notamment Map, Blueprint, Material, Texture, Static Mesh, Skeletal Mesh, Animation, Niagara, Audio, Data Asset et Level Sequence.

Un asset impossible à identifier proprement reste classé `Generic Unreal Asset`.

> Cette analyse ne remplace pas une désérialisation complète UE4/UE5 et ne nécessite pas Unreal Engine.

---

## Traductions de l'interface

Les traductions de l'application sont dans :

```text
lang/
```

Langues fournies : Français, English, Español et Deutsch.

Pour ajouter une langue, copier un fichier existant, modifier `meta` et `strings`, puis recharger le dashboard. La langue apparaît automatiquement dans le sélecteur.

---

## Documentation multilingue GitHub

Le dépôt contient également :

```text
README.md       → Français
README.en.md    → English
README.es.md    → Español
README.de.md    → Deutsch
```

---

## Licence

Project Language Dashboard est un projet **open source** distribué sous la **Mozilla Public License 2.0 (MPL-2.0)**.

La MPL-2.0 utilise un copyleft au niveau des fichiers : les modifications apportées aux fichiers couverts restent sous MPL-2.0 lorsqu'elles sont distribuées, tandis qu'un travail plus large peut contenir des fichiers sous d'autres conditions, sous réserve des obligations de la licence.

Consulter [`LICENSE`](./LICENSE) pour le texte complet.

---

## Vérification des mises à jour

Après le chargement de l’interface, le dashboard vérifie la dernière release publiée de `GsKizuna/Project-Language-Dashboard` via l’API GitHub Releases. L’état apparaît dans l’en-tête : version à jour, mise à jour disponible ou vérification indisponible.

La vérification est **non bloquante** : une panne réseau ou GitHub n’empêche jamais le dashboard de démarrer. Les résultats sont mis en cache pendant 6 heures. Le bouton **Vérifier** situé à côté de la version force une nouvelle requête immédiatement et contourne ce cache. Pour désactiver cette requête sortante :

```text
DASHBOARD_UPDATE_CHECK=0
```

---

## Sécurité

Le dashboard est principalement prévu pour un usage local et ne possède pas actuellement de couche d'authentification.

Ne pas l'exposer directement à Internet sans protections adaptées.

Voir [`SECURITY.md`](./SECURITY.md).

---

## Contribution

Les contributions sont les bienvenues sous MPL-2.0.

Voir [`CONTRIBUTING.md`](./CONTRIBUTING.md).

---

## Liens

- **GitHub :** [GsKizuna](https://github.com/GsKizuna)
- **Page de présentation :** [stargate.galactique.free.fr](http://stargate.galactique.free.fr/)
- **Changelog :** [`CHANGELOG.md`](./CHANGELOG.md)
- **Licence :** [`LICENSE`](./LICENSE)

---

<div align="center">

**Project Language Dashboard**  
**Version 1.1.0**

Copyright © Damien James Ramon · **MPL-2.0**

[GitHub](https://github.com/GsKizuna) · [Page de présentation](http://stargate.galactique.free.fr/)

</div>
