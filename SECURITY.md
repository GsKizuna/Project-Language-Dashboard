# Sécurité

**Langues :** **Français** · [English](./SECURITY.en.md) · [Español](./SECURITY.es.md) · [Deutsch](./SECURITY.de.md)

## Déploiement prévu

Project Language Dashboard est conçu principalement comme un **outil de développement local**.
Par défaut, le serveur hors Docker écoute uniquement sur `127.0.0.1`.

L'application ne fournit actuellement aucun système d'authentification ou
d'autorisation utilisateur.

Ne l'exposez pas directement sur Internet.

Si vous rendez le dashboard accessible depuis un autre appareil ou un autre
réseau, protégez-le avec un reverse proxy correctement configuré, une
authentification, TLS, des règles de pare-feu et des contrôles d'accès réseau.

## Accès au système de fichiers

Le dashboard analyse les chemins de projets configurés par l'opérateur.

Les exemples Docker montent les projets en lecture seule avec `:ro`, ce qui est
fortement recommandé.

Avant de partager des logs, captures d'écran, rapports de bugs, bases de
données ou fichiers de configuration, vérifiez qu'ils ne contiennent pas :

- des chemins privés ;
- des noms de projets confidentiels ;
- des informations personnelles ;
- des secrets, jetons ou identifiants ;
- toute autre information sensible.

## Signalement d'un problème de sécurité

Évitez de publier des détails sensibles concernant une vulnérabilité dans une
issue GitHub publique.

Pour signaler un problème de sécurité, contactez le mainteneur via :

- GitHub : https://github.com/GsKizuna
- Page de présentation : http://stargate.galactique.free.fr/

Merci de fournir suffisamment d'informations pour reproduire et comprendre le
problème, tout en évitant d'inclure des données privées inutiles.

## Vérification des releases

Par défaut, le dashboard effectue une requête HTTPS sortante vers `api.github.com` afin de comparer la version locale avec la dernière release publiée. Cette vérification ne transmet pas les chemins ni le contenu des projets. Le bouton **Vérifier** peut déclencher la même requête immédiatement en contournant le cache local de 6 heures. La fonctionnalité peut être désactivée avec `DASHBOARD_UPDATE_CHECK=0`.
