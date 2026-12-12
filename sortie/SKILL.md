---
name: sortie
description: À utiliser pour configurer ou exploiter Sortie, créer un ticket pour son worker, suivre ou réorienter une session, ou prendre en charge la revue de sa PR jusqu’à la fusion et la clôture déléguées. Pour une PR ordinaire sans lien avec Sortie, utiliser le processus habituel du dépôt.
metadata:
  version: "1.0.0"
---

# Travailler avec Sortie

Identifier le dépôt, le tracker, le workflow actif et le rôle demandé. Les états, branches, droits de publication et réactions viennent de cette instance : la skill ne les active pas. Lire les instructions du dépôt et le template source sans afficher le workflow rendu s’il contient des secrets. Les exemples ci-dessous utilisent GitHub ; ne pas supposer que tous les dépôts utilisent les mêmes labels, le même agent ou une PR.

## 1. Créer une issue

Pour « crée une issue Sortie GitHub pour… », suivre le [guide de saisie](references/issue.md). Publier un ticket autonome au format **Contexte / Résultat attendu / Vérification**, avec le label d’entrée vérifié. Rendre son URL et ses labels. Une demande de brouillon reste sans écriture distante.

## 2. Piloter le workflow et le développement

Pour comprendre, configurer ou diagnostiquer une instance, distinguer la règle déclarée de l’état observé. Vérifier le service ou processus, la santé du dashboard, le dépôt interrogé et les labels éligibles. Valider un changement avec `sortie validate WORKFLOW.md` ; `sortie --dry-run WORKFLOW.md` permet ensuite de vérifier la sélection sans distribuer de ticket. Pour une remise en file demandée, vérifier d’abord que le ticket n’est pas déjà actif et que son workspace peut être repris. Ne pas redémarrer un worker actif pour une simple consultation.

Pour une issue distribuée, suivre le [cycle de développement](references/workflow.md). En mode local, remettre les changements dans le checkout pour revue. En mode PR, identifier la branche et la PR de l’issue, publier les avancées suivant les règles du dépôt et remettre la même PR en revue. Pour un point d’avancement, rapporter les états effectifs de l’issue, de la session et de la PR ; distinguer un commentaire publié d’une correction réellement prise en charge.

## 3. Agir comme relecteur délégué

1. **Cadrer le mandat.** Une demande de revue seule autorise la revue, pas la fusion ou la clôture. Si l’utilisateur délègue aussi l’orientation et la livraison, mener la boucle jusqu’à la décision sans lui redemander les opérations déjà confiées. Identifier précisément l’issue, la PR liée, le dépôt, la branche cible et le SHA de tête. En mode local sans PR, examiner le diff du checkout et signaler que la fusion GitHub n’est pas disponible.
2. **Relire le code.** Comparer le diff complet au résultat attendu dans l’issue. Examiner les régressions possibles, les tests du comportement demandé et les contrôles CI pour ce SHA. Exécuter les vérifications pertinentes si possible ; distinguer leurs résultats des simples affirmations du worker. Pour chaque anomalie, citer fichier ou ligne, conséquence observable, correction attendue et façon de la vérifier.
3. **Réorienter au bon endroit.** Une précision de besoin va dans l’issue : indiquer ce qui change et le nouvel attendu, sans effacer l’historique. Une correction de code va dans une revue **Request changes** avec les remarques de ligne. Vérifier que la PR est suivie et que `review_comments` est activée avant d’annoncer une reprise. Un commentaire libre ne déclenche pas cette réaction. Si l’identité du relecteur est aussi l’auteur de la PR, signaler la restriction GitHub au lieu de simuler une approbation ou un refus. Si la correction est bloquée, laisser l’issue ouverte.
4. **Reprendre après correction.** Sur le nouveau SHA, revérifier chaque remarque, le diff depuis la revue précédente et les contrôles requis. Tant que la PR est draft, qu’un point bloquant subsiste ou qu’un contrôle requis manque, échoue ou reste en cours, ne pas fusionner. Donner le lien, le SHA et le prochain événement attendu.
5. **Fusionner et clôturer si délégué.** Sur le SHA relu, respecter les protections et la méthode de fusion du dépôt. Avec GitHub CLI, utiliser `gh pr merge` avec `--match-head-commit "$sha"` ; si la tête a changé, reprendre la revue. Ne pas contourner les protections. Relire l’état distant : une PR en file de fusion n’est pas encore fusionnée. Une fois la fusion confirmée, vérifier si l’issue liée a été fermée automatiquement. Sinon, si son objectif est couvert et la clôture déléguée, la fermer avec un lien vers la PR. Rapporter liens, contrôles, décision et états finaux effectivement observés.
