# MangoFlow — Points d'Amélioration du Cahier des Charges v1.0

## Suivi de validation

> Ce document recense tous les points manquants, insuffisants ou incohérents identifiés dans le cahier des charges MangoFlow v1.0.
> Chaque point sera traité et intégré dans le cahier des charges. Une fois intégré, son statut passera à `[x]`.

**Légende des statuts :**
- `[ ]` — À traiter
- `[~]` — En cours de rédaction
- `[x]` — Intégré dans le cahier des charges
- `[—]` — Rejeté (avec justification)

---

## 1. Spécifications insuffisantes pour l'implémentation

### 1.1 Compilateur de Templates (`{% query %}`)

- [x] **1.1.1** Spécifier le mécanisme de compilation de `{% query %}` en code ORM Django (pipeline de compilation, AST, vues générées) — *Ajouté en section 8.3.1*
- [x] **1.1.2** Formaliser le langage d'expression utilisé dans les attributs `filter=`, `annotate=`, `order=` (grammaire, opérateurs supportés, fonctions autorisées) — *Ajouté en section 8.3.2*
- [x] **1.1.3** Documenter la gestion des filtres complexes (Q objects, lookups chaînés comme `title__icontains`, expressions conditionnelles) — *Ajouté en sections 8.3.2 et 8.3.6*
- [x] **1.1.4** Spécifier l'algorithme de détection automatique de `select_related`/`prefetch_related` (analyse statique des templates, limites, fallback manuel) — *Ajouté en section 8.3.1 étape 4*
- [x] **1.1.5** Définir les restrictions de sécurité sur les champs accessibles via `{% query %}` (whitelist/blacklist, champs sensibles) — *Ajouté en section 8.3.4*

### 1.2 Morphing DOM

- [x] **1.2.1** Spécifier l'algorithme de morphing DOM utilisé (librairie existante : morphdom, idiomorph, ou algorithme custom) — *Ajouté en section 11.3.1*
- [x] **1.2.2** Documenter la gestion des cas limites : éléments avec event listeners, iframes, vidéos en lecture, champs de formulaire avec focus, éléments third-party — *Ajouté en section 11.3.2*
- [x] **1.2.3** Spécifier l'interaction entre le morphing et les états `x-data` réactifs (préservation, réinitialisation, réconciliation) — *Ajouté en section 11.3.3*

### 1.3 Système réactif `x-*`

- [x] **1.3.1** Définir formellement le langage d'expression dans les attributs `x-*` (JavaScript brut, sous-ensemble, langage custom, grammaire) — *Ajouté en section 8.5.1*
- [x] **1.3.2** Spécifier la résolution des variables dans les expressions `x-*` (scope `x-data` parent, contexte serveur, stores, ordre de priorité) — *Ajouté en section 8.5.2*
- [x] **1.3.3** Documenter le cycle de vie des composants réactifs (initialisation, destruction, re-initialisation après navigation SPA) — *Ajouté en section 8.5.3*
- [x] **1.3.4** Spécifier la gestion des erreurs dans les expressions (variable inexistante, expression invalide, messages d'erreur en dev) — *Ajouté en section 8.5.4*

### 1.4 Stores — Synchronisation Python / JavaScript

- [x] **1.4.1** Spécifier le mécanisme de propagation serveur → client (WebSocket, réponses d'actions, polling, événements SSE) — *Ajouté en section 12.4.2*
- [x] **1.4.2** Documenter la gestion des conflits de version des stores persistés dans localStorage (migration de schéma entre déploiements) — *Ajouté en section 12.4.3*
- [x] **1.4.3** Clarifier où s'exécutent les méthodes du store (`add_item`, `remove_item`) : côté client, côté serveur, ou les deux (et comment) — *Ajouté en section 12.4.1*
- [x] **1.4.4** Spécifier le mécanisme de transpilation/mapping des `@computed` et méthodes Python vers JavaScript (transpilation, code generation, ou runtime bridge) — *Ajouté en section 12.4.1*
- [x] **1.4.5** Documenter la résolution de conflits pour les stores serveur partagés (dernière écriture gagne, CRDT, merge custom) — *Ajouté en section 12.4.4*

### 1.5 Server Actions — Protocole RPC

- [x] **1.5.1** Spécifier le protocole RPC : format requête/réponse, headers, content-type, codes d'erreur — *Ajouté en sections 10.6.1 et 10.6.2*
- [x] **1.5.2** Documenter le mécanisme d'upload de fichiers via actions (multipart, chunked, progression) — *Ajouté en section 10.6.1*
- [x] **1.5.3** Spécifier le mécanisme d'optimistic updates (déclaration, rendu optimiste, rollback en cas d'échec) — *Ajouté en section 10.6.3*
- [x] **1.5.4** Détailler le fonctionnement de `@action(realtime=True)` : sélection des clients destinataires, channel de broadcast, granularité — *Ajouté en section 10.6.4*
- [x] **1.5.5** Spécifier le comportement en cas de timeout (durée, feedback client, annulation serveur) — *Ajouté en section 10.7.1*
- [x] **1.5.6** Clarifier si les actions s'exécutent dans une transaction DB par défaut (et comment le configurer) — *Ajouté en section 10.7.2*

### 1.6 Live Queries

- [x] **1.6.1** Documenter les limites de la détection de changements (`post_save` ne couvre pas `bulk_update`, `QuerySet.update()`, raw SQL, modifications externes) — *Ajouté en section 20.3.1*
- [x] **1.6.2** Spécifier comment le framework évalue si un nouveau record correspond au filtre d'une live query (réévaluation du queryset, index, performance) — *Ajouté en section 20.3.2*
- [x] **1.6.3** Documenter la gestion déconnexion/reconnexion WebSocket (rattrapage des événements manqués, re-synchronisation) — *Ajouté en section 20.3.3*
- [x] **1.6.4** Spécifier les limites d'échelle (nombre de live queries par client, nombre de clients par channel) — *Ajouté en section 20.3.4*

### 1.7 Formulaires

- [x] **1.7.1** Spécifier le mécanisme de mapping validators Python → validation JavaScript côté client (quels validators sont traduits, lesquels ne le sont pas) — *Ajouté en sections 9.7.1 et 9.7.2*
- [x] **1.7.2** Documenter les limites de la validation client auto (validators custom avec requêtes BDD, cross-field validation) — *Ajouté en sections 9.7.2 et 9.7.3*
- [x] **1.7.3** Spécifier la gestion des formsets dynamiques : mise à jour du management form Django, préfixes, ajout/suppression côté client — *Ajouté en section 9.8*

### 1.8 Traitement d'images

- [x] **1.8.1** Spécifier le mécanisme technique des `processors` sur ImageField (champ custom, signal post_save, pipeline) — *Ajouté en section 19.3.1*
- [x] **1.8.2** Documenter les dépendances requises (Pillow, libvips, etc.) et leur gestion — *Ajouté en section 19.3.3*

---

## 2. Absences critiques

### 2.1 Architecture et concepts fondamentaux

- [x] **2.1.1** Ajouter un mécanisme de vues Python classiques (fichier `.py` co-localisé avec le `.html` dans `pages/` pour fournir le contexte, équivalent de `get_context_data`) — *Ajouté en section 8.3.6*
- [x] **2.1.2** Définir une stratégie de modularité multi-domaines pour remplacer le concept d'apps Django (packages dans `models/`, `actions/`, ou modules par domaine métier) — *Ajouté en section 4.3*
- [x] **2.1.3** Ajouter le support SSG (Static Site Generation) et/ou ISR (Incremental Static Regeneration) — *Ajouté en section 7.9*
- [x] **2.1.4** Spécifier la génération et le nommage automatique des routes pour `reverse()` et les liens nommés — *Ajouté en section 7.7*
- [x] **2.1.5** Documenter la coexistence file-based routing + `urls.py` classique pour l'adoption progressive — *Ajouté en section 4.4*

### 2.2 API

- [x] **2.2.1** Ajouter le versioning d'API (`/api/v1/`, `/api/v2/`) — *Ajouté en section 7.5.1*
- [x] **2.2.2** Ajouter la génération automatique de documentation OpenAPI/Swagger pour les routes API — *Ajouté en section 7.5.2*
- [x] **2.2.3** Ajouter le support de content negotiation (JSON, XML, MessagePack, etc.) — *Ajouté en section 7.5.3*
- [x] **2.2.4** Évaluer et documenter le support GraphQL (intégré ou via plugin) — *Ajouté en section 7.5.5*

### 2.3 Infrastructure et déploiement

- [x] **2.3.1** Ajouter des routes de healthcheck (`/health`, `/readiness`, `/liveness`) pour les déploiements containerisés — *Ajouté en section 34.6*
- [x] **2.3.2** Ajouter la gestion multi-environnements (`.env.development`, `.env.production`, `.env.local`, `.env.staging`) — *Ajouté en section 34.7*
- [x] **2.3.3** Ajouter les commandes `mango db backup` et `mango db restore` — *Ajouté en section 34.8*
- [x] **2.3.4** Spécifier le scaling horizontal WebSocket (sticky sessions, load balancing, Redis pub/sub) — *Ajouté en section 34.9*
- [x] **2.3.5** Spécifier la gestion des workers async (commande CLI, nombre de workers, monitoring, dashboard des tâches) — *Ajouté en section 34.10*
- [x] **2.3.6** Intégrer le connection pooling dans la configuration (`Config.Database`) — *Ajouté en section 34.11*

### 2.4 Fonctionnalités attendues d'un framework moderne

- [x] **2.4.1** Ajouter une section **Accessibilité (a11y)** : ARIA, navigation clavier, lecteurs d'écran, composants accessibles par défaut — *Ajouté en section 40*
- [x] **2.4.2** Ajouter le support **PWA** : Service Workers, manifeste, support offline, installation — *Ajouté en section 41*
- [x] **2.4.3** Ajouter un système de **feature flags** intégré — *Ajouté en section 42*
- [x] **2.4.4** Évaluer et documenter le support **multi-tenancy** (isolation données, schémas PostgreSQL, domaines custom) — *Ajouté en section 46*
- [x] **2.4.5** Ajouter le **tracking analytics côté client** compatible avec la navigation SPA — *Ajouté en section 45*
- [x] **2.4.6** Ajouter le support des **formulaires multi-étapes** (wizards) — *Ajouté en section 9.9*
- [x] **2.4.7** Ajouter la gestion du **concurrent editing** (versioning optimiste, ETag, detection de conflits) — *Ajouté en section 43*
- [x] **2.4.8** Ajouter la **restauration de la position de scroll** en navigation SPA (back/forward) — *Ajouté en section 11.3.4*
- [x] **2.4.9** Ajouter la stratégie de **chargement des fonts** (font-display, preload, self-hosting) — *Ajouté en section 44*

---

## 3. Contradictions et incohérences

- [x] **3.1** Clarifier "Zero JavaScript Required" vs le fait que les expressions `x-*` sont du JavaScript inline — *Corrigé en section 1.2 ("Zero JavaScript Files") et 8.5.1*
- [x] **3.2** Revoir les claims de "Progressive Enhancement" — documenter honnêtement ce qui fonctionne et ce qui ne fonctionne pas sans JS — *Corrigé en sections 1.2 et 11.6 (tableau détaillé avec/sans JS)*
- [x] **3.3** Revoir l'objectif de 15 KB gzippé pour le runtime — soit augmenter le budget, soit réduire le scope, soit justifier avec un plan technique détaillé — *Corrigé en sections 11.1 et 11.2 (budget révisé à ~22 KB, tree-shaking par page, justification technique)*
- [x] **3.4** Adresser la dépendance à Django 6.0 (version non publiée) — plan de fallback si les APIs changent — *Corrigé en section 2.4.1 (cible Django 5.2 LTS, couche mangoflow.compat, packages tiers pour CSP et Tasks)*
- [x] **3.5** Fusionner ou différencier clairement `__guard.py` et `__middleware.py` avec des cas d'usage distincts — *Corrigé en section 4.2 (tableau comparatif, exemples, équivalents Django)*
- [x] **3.6** Clarifier l'emplacement du code admin (dans `models/` ? dans `admin.py` séparé ? auto-généré ?) — *Corrigé en section 21.3 (deux options documentées, auto-découverte)*
- [x] **3.7** Différencier clairement les routes API (`pages/api/`) et les server actions (`actions/`) — quand utiliser l'un vs l'autre — *Ajouté en section 7.5.4 (tableau comparatif)*
- [x] **3.8** Définir la frontière entre `plugins` MangoFlow et `INSTALLED_APPS_EXTRA` Django — *Corrigé en section 36.3 (tableau comparatif, règle simple)*

---

## 4. Cas limites non adressés

- [x] **4.1** Spécifier la résolution des conflits de routes : `[slug].html` vs `[id].html`, `about.html` vs `about/index.html` (ordre de priorité, détection, erreurs) — *Ajouté en section 7.2.1*
- [x] **4.2** Documenter la sécurité des `{% query %}` : restrictions sur les modèles/champs accessibles, protection contre l'exposition de données sensibles — *Déjà couvert en section 8.3.4*
- [x] **4.3** Spécifier la validation et sanitisation des paramètres d'URL dans les expressions de filtre (`filter='room_id=url.room_id'`) — *Déjà couvert en section 8.3.3*
- [x] **4.4** Documenter le support des composants récursifs (protection contre la récursion infinie, profondeur max) — *Ajouté en section 8.4.1*
- [x] **4.5** Ajouter la restauration de la position de scroll lors du back/forward navigateur — *Déjà couvert en section 11.3.4*
- [x] **4.6** Ajouter le support des formulaires multi-étapes (wizards) — *Déjà couvert en section 9.9*
- [x] **4.7** Spécifier la stratégie de concurrent editing / race conditions (versioning optimiste, détection de conflits) — *Déjà couvert en section 43*
- [x] **4.8** Documenter le comportement en cas de timeout des server actions (durée, feedback, annulation) — *Déjà couvert en section 10.7.1*
- [x] **4.9** Clarifier si les server actions s'exécutent dans une transaction DB par défaut — *Déjà couvert en section 10.7.2*
- [x] **4.10** Spécifier le comportement du HMR quand la structure du template change (nouvel `x-data`, suppression de scope) — *Ajouté en section 37.2.1*

---

## 5. Problèmes de faisabilité technique

- [x] **5.1** Détailler l'approche technique pour la détection automatique de `select_related`/`prefetch_related` (analyse statique, limites, override manuel) — *Déjà couvert en section 8.3.1 étape 4*
- [x] **5.2** Spécifier l'approche de transpilation/génération Python → JavaScript pour les stores (code generation au build, runtime bridge, ou sous-ensemble Python supporté) — *Déjà couvert en section 12.4.1*
- [x] **5.3** Documenter les limites de l'invalidation de cache via signals et les solutions alternatives (`QuerySet.update()`, `bulk_create()`, raw SQL) — *Déjà couvert en sections 8.3.5 et 20.3.1*
- [x] **5.4** Définir les limites de la validation client auto et les fallback (validators traduisibles vs non-traduisibles, validation serveur obligatoire) — *Déjà couvert en sections 9.7.1 et 9.7.2*
- [x] **5.5** Spécifier le mécanisme technique des styles scopés (préfixes CSS uniques, sélecteurs de données, Shadow DOM, avantages/inconvénients) — *Ajouté en section 18.3.1*
- [x] **5.6** Détailler le mécanisme de HMR pour les templates serveur (refetch, morphing, préservation d'état `x-*`) — *Déjà couvert en section 37.2.1*

---

## 6. Lacunes de sécurité

- [x] **6.1** Spécifier la protection contre l'injection ORM via `{% query %}` (sanitisation des paramètres utilisateur, whitelist de champs, lookups interdits comme `password__startswith`) — *Déjà couvert en section 8.3.4*
- [x] **6.2** Documenter la protection XSS dans les expressions `x-*` et `x-html` (sanitisation, CSP nonces, politique par défaut) — *Ajouté en section 14.1.2 (enrichi)*
- [x] **6.3** Revoir la politique par défaut des server actions : rendre `auth_required=True` le défaut, ou ajouter un `@action(public=True)` explicite — *Déjà couvert en section 10.8.1*
- [x] **6.4** Spécifier le backend de stockage du rate limiting (mémoire, Redis, BDD) et le comportement en multi-instance — *Ajouté en section 14.1.7 (enrichi)*
- [x] **6.5** Documenter la politique de sérialisation par défaut des modèles : opt-in explicite des champs exposés plutôt qu'exposition automatique — *Ajouté en section 14.1.8*
- [x] **6.6** Ajouter un avertissement sur `allowed_hosts=['*']` et `DEBUG=True` en production dans la documentation de configuration — *Ajouté en section 14.3.2*
- [x] **6.7** Spécifier le mécanisme de `secret_key='auto'` : stockage, persistance, fichier `.gitignore`, comportement au redémarrage — *Ajouté en section 14.3.1*
- [x] **6.8** Détailler la gestion JWT : rotation des tokens, refresh token, révocation, durée de vie, stockage côté client (localStorage vs httpOnly cookie) — *Ajouté en section 14.4*

---

## 7. Lacunes d'expérience développeur

- [x] **7.1** Spécifier la qualité et le format des messages d'erreur pour chaque abstraction MangoFlow (fichier, ligne, suggestion de correction) — *Ajouté en section 35.3*
- [x] **7.2** Documenter le workflow de debugging (pdb/breakpoints dans les actions, compatibilité serveur multi-processus Django + Vite) — *Ajouté en section 37.3*
- [x] **7.3** Ajouter la génération de types TypeScript pour les actions, stores et composants (pour les développeurs qui écrivent du JS custom) — *Ajouté en section 37.4*
- [x] **7.4** Planifier l'auto-complétion dans les templates (extension VS Code, LSP) comme fonctionnalité non-optionnelle pour la v1.0 — *Ajouté en section 37.5 (extension v1.0, plus "future")*
- [x] **7.5** Ajouter un mécanisme d'eject partiel (configuration Vite custom, override du build, accès au settings.py généré) — *Ajouté en section 37.6*
- [x] **7.6** Documenter les outils de diagnostic du runtime client (logs, inspecteur, source maps en dev) — *Ajouté en section 37.7*
- [x] **7.7** Ajouter un framework de tests pour la réactivité `x-*` sans Playwright (tests d'intégration légers HTML + JS) — *Ajouté en section 22.8*

---

## 8. Migration et adoption

- [x] **8.1** Ajouter un guide et un outil de migration depuis un projet Django existant (`mango migrate-project`, conversion progressive) — *Ajouté en sections 47.1.1 et 47.1.2 (+ section 4.4.3)*
- [x] **8.2** Documenter la stratégie d'adoption progressive (MangoFlow pour certaines pages, vues Django classiques pour d'autres, coexistence `urls.py`) — *Déjà couvert en section 4.4 + enrichi en 47.1.2*
- [x] **8.3** Discuter et atténuer le vendor lock-in (couche d'abstraction, export vers Django standard, documentation de migration sortante) — *Ajouté en section 47.2 (évaluation honnête, mango eject, atténuation)*
- [x] **8.4** Documenter la compatibilité avec les outils Django tiers (django-debug-toolbar, django-silk, django-extensions, template tags tiers, middlewares tiers) — *Ajouté en section 47.3*
- [x] **8.5** Définir la taille d'équipe nécessaire et les compétences requises pour implémenter la roadmap — *Ajouté en section 47.6.3*
- [x] **8.6** Ajouter une politique de versioning sémantique, de dépréciation et de guides de migration entre versions majeures — *Ajouté en section 47.5*
- [x] **8.7** Adresser la dépendance Node.js : documenter les alternatives (esbuild standalone, Bun) ou justifier le choix — *Ajouté en section 47.4*
- [x] **8.8** Ajouter une stratégie pédagogique (tutoriels progressifs, documentation par niveau, exemples de projets complets) — *Ajouté en section 47.6*

---

## 9. Spécifications techniques de niveau 2 à produire

> Ces documents sont des prérequis avant le début de l'implémentation.

- [x] **9.1** Spécification technique du **compilateur de templates** (grammaire, pipeline de compilation, AST, vues générées, sécurité) — *Intégrée dans les sections 8.3.1 à 8.3.6 — voir index récapitulatif*
- [x] **9.2** Spécification technique du **runtime client** (architecture des modules, API interne, budget taille par module, tests) — *Intégrée dans les sections 11.1-11.6, 8.5.1-8.5.4, 37.7 — voir index récapitulatif*
- [x] **9.3** Spécification technique du **protocole d'actions** (format requête/réponse, gestion d'erreurs, upload, streaming, optimistic updates) — *Intégrée dans les sections 10.6.1-10.6.4, 10.7, 10.8 — voir index récapitulatif*
- [x] **9.4** Spécification technique de la **synchronisation des stores** (sérialisation, propagation, conflits, transpilation Python → JS) — *Intégrée dans les sections 12.4.1-12.4.4 — voir index récapitulatif*
- [x] **9.5** Spécification technique du **système de vues implicites** (génération, contexte, fallback vers vues Python classiques) — *Intégrée dans les sections 8.3.1, 8.3.6, 4.4.1-4.4.2 — voir index récapitulatif*
- [x] **9.6** Spécification technique du **morphing DOM** (algorithme, préservation d'état, cas limites, performance) — *Intégrée dans les sections 11.3.1-11.3.4, 37.2.1 — voir index récapitulatif*

---

## Statistiques

| Catégorie | Total | Traités | Restants |
|---|---|---|---|
| 1. Spécifications insuffisantes | 26 | 26 | 0 |
| 2. Absences critiques | 22 | 22 | 0 |
| 3. Contradictions / incohérences | 8 | 8 | 0 |
| 4. Cas limites | 10 | 10 | 0 |
| 5. Faisabilité technique | 6 | 6 | 0 |
| 6. Sécurité | 8 | 8 | 0 |
| 7. Expérience développeur | 7 | 7 | 0 |
| 8. Migration et adoption | 8 | 8 | 0 |
| 9. Specs techniques niveau 2 | 6 | 6 | 0 |
| **TOTAL** | **101** | **101** | **0** |

---

*Document créé le 5 avril 2026*
*Dernière mise à jour : 5 avril 2026 — TOUS LES POINTS TRAITÉS*
