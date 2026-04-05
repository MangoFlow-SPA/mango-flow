# MangoFlow — Points d'amélioration issus de l'analyse concurrentielle Next.js

## Suivi de validation

> Points identifiés à partir des faiblesses de Next.js que MangoFlow doit adresser
> pour se positionner comme une alternative supérieure.

**Légende :** `[ ]` À traiter · `[x]` Intégré dans le CdC

---

## Points à intégrer dans le Cahier des Charges

- [x] **NX-1** Ajouter le support **2FA/MFA** natif (pas juste "plugin prévu") — Next.js n'a aucun auth, MangoFlow doit aller plus loin — *Ajouté en section 13.6*
- [x] **NX-2** Ajouter un système de **monitoring et métriques intégrées** (requêtes/s, temps de réponse, queries SQL, erreurs) — Next.js n'en a aucun — *Ajouté en section 23.4*
- [x] **NX-3** Ajouter un **outil de debug/visualisation du cache** — le cache chaotique est la faiblesse #1 de Next.js — *Ajouté en section 16.5*
- [x] **NX-4** Spécifier les garanties de **stabilité mémoire et zero-downtime deployments** — vs les fuites mémoire et problèmes de déploiement roulant de Next.js — *Ajouté en section 34.12*
- [x] **NX-5** Spécifier le **streaming de réponse** pour les actions longues (génération IA, exports) — Next.js a le streaming RSC, MangoFlow doit rivaliser — *Ajouté en section 10.9*
- [x] **NX-6** Ajouter une section **intégration Data Science / ML** — avantage unique Python que Next.js ne peut pas offrir — *Ajouté en section 46bis*
- [x] **NX-7** Ajouter le **type-safe routing** avec génération de helpers typés — Next.js n'en a pas nativement, MangoFlow peut faire mieux — *Ajouté en section 7.7.1*

---

| Total | Traités | Restants |
|---|---|---|
| 7 | 7 | 0 |

*Créé le 5 avril 2026*
