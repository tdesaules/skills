---
name: sortie
description: À utiliser pour « crée une issue Sortie GitHub pour… » et les demandes équivalentes de création d’un nouveau ticket prêt pour Sortie. Ne couvre pas les brouillons, la remise en file de tickets existants ni la réalisation du travail.
---

# Créer une issue Sortie GitHub

La demande autorise la création d’une issue avec le label qui déclenche le worker. Le ticket doit être exécutable sans accès à la conversation.

## Identifier la cible

- Identifier le dépôt, ses instructions et l’instance qui le surveille. Lire sa documentation ou son template source, jamais le workflow privé rendu avec ses secrets.
- Vérifier le label d’entrée et les éventuels filtres de sélection. Dans `tdesaules/chez-moi`, voir `.chezmoidata/sortie.yaml` et `dot_config/sortie/private_WORKFLOW.md.tmpl`. Ne pas transposer les labels à un autre dépôt.
- Chercher un doublon avec `gh issue list -R OWNER/REPO --state open --search "…"`. Si le travail est déjà suivi, rendre le lien sans modifier ni relancer le ticket.
- Si plusieurs résultats incompatibles sont possibles, demander lequel est attendu. Sinon, rédiger directement.

## Rédiger le corps

Titre : **verbe + résultat concret**, dans la langue du demandeur. Utiliser les trois rubriques ci-dessous pour chaque issue (traduire les titres si nécessaire). Remplacer les indications par les faits propres à la tâche.

```markdown
## Contexte
Où se situe le besoin et que se passe-t-il aujourd’hui ? Pour un bug, donner la reproduction connue.

## Résultat attendu
Décrire le changement observable. Mentionner uniquement les contraintes qui changent la solution.

## Vérification
Indiquer une commande ou une action manuelle, puis le résultat qui permettra de constater le succès.
```

Ajouter un chemin vérifié, un exemple ou un lien si cela évite une ambiguïté. Ne pas inventer de commande, imposer un plan technique inutile ni annoncer un test comme déjà réussi. Les consignes permanentes (commit, revue, push) restent dans le workflow du dépôt.

## Publier et vérifier

Vérifier les labels existants (`gh label list -R OWNER/REPO`). Appliquer le label d’entrée dès la création, par exemple `sortie-ready` sur `tdesaules/chez-moi`. Ajouter un label thématique uniquement s’il existe et s’applique. Ne pas créer de labels ni attribuer `sortie-in-progress`, `sortie-review` ou `sortie-done` à la création.

Utiliser `gh issue create -R "$repo" --title "$titre" --body-file "$fichier" --label "$entree"` avec le Markdown en fichier ou sur stdin. Ne pas interpoler le contenu dans une commande shell. Relire l’issue via `gh issue view URL --json url,title,labels,state`, puis rendre le lien et les labels observés. « Mise en file » ne signifie pas que le worker a commencé ou terminé.
