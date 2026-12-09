# Administration des groupes - 1.0.1

Arreter le dashboard, sauvegarder le dossier existant et sa base SQLite, puis copier les fichiers de cette archive par-dessus le projet existant. Ne pas supprimer dashboard.db, data/, logs/ ou .git. Redemarrer avec le script habituel. Les nouvelles tables sont creees automatiquement.

Ouvrir /admin depuis le bouton Administration. Creer un groupe, choisir sa couleur, son ordre, plusieurs prefixes facultatifs et/ou les projets a affecter. Un projet appartient a tous les groupes dont une affectation manuelle ou un prefixe correspond. Le compteur global compte chaque projet une seule fois. Les statistiques de chaque groupe incluent ses propres projets; les totaux des groupes peuvent donc se chevaucher. Les anciennes affectations sont migrees automatiquement vers une cle composee (path, group_id). Les fonds des groupes utilisent leur couleur avec une teinte sombre. Les groupes masques ne sont pas affiches sur le dashboard. Les projets non classes restent visibles. Les affectations sont conservees par chemin, meme si le cache est vide; un changement de chemin necessite une nouvelle affectation.

L'administration est en francais et destinee a un usage local de confiance. Elle dispose d'une protection CSRF mais pas d'une authentification utilisateur; ne pas exposer le service sur Internet. Les icones personnalisees ne sont pas incluses.

Validation: 18 tests existants passent; syntaxe Python et JavaScript verifiee. Le nouveau test Flask est fourni mais non execute faute de dependance Flask dans l'environnement de validation. Pour le lancer: python -m pip install -r requirements-dev.txt puis python -m pytest.
