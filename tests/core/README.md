# Tests - Module Core

Ce dossier contient les tests unitaires et d'intégration pour le module `core` de l'application.

## Structure des tests

```
tests/
├── test_helpers.py                      # Classes helper pour les tests (InMemoryRepository, TestLogger)
└── core/
    ├── conftest.py                      # Fixtures pytest partagées
    ├── test_document_entity.py        # Tests pour DocumentEntity (domain)
    ├── test_document_create_usecase.py # Tests pour CreateDocumentUseCase
    ├── test_document_get_usecase.py    # Tests pour GetDocumentUseCase
    ├── test_document_list_usecase.py   # Tests pour ListDocumentsUseCase
    └── test_document_service.py        # Tests pour DocumentUseCases (facade)
```

## Philosophie des tests

Ces tests sont écrits **sans utilisation de mocks** (Mock, MagicMock, etc.). À la place, nous utilisons:

- **InMemoryDocumentRepository**: Implémentation concrète du repository en mémoire
- **TestLogger**: Implémentation concrète du logger qui capture les logs en mémoire

Cette approche permet de:
- Tester le comportement réel du code
- Détecter les problèmes d'intégration entre composants
- Simplifier la maintenance des tests
- Rendre les tests plus lisibles et compréhensibles

## Exécuter les tests

### Tous les tests du module core

```bash
python -m pytest tests/core/ -v
```

### Un fichier de test spécifique

```bash
python -m pytest tests/core/test_document_entity.py -v
```

### Un test spécifique

```bash
python -m pytest tests/core/test_document_entity.py::TestDocumentEntity::test_create_document_with_auto_uuid -v
```

### Avec rapport de couverture

```bash
python -m pytest tests/core/ --cov=core --cov-report=term-missing
```

### Avec rapport de couverture HTML

```bash
python -m pytest tests/core/ --cov=core --cov-report=html
open htmlcov/index.html
```

## Couverture de code

La suite de tests actuelle atteint une couverture de **91%** du module core:

- ✅ **100%** - `core/domain/document_entity.py`
- ✅ **100%** - `core/use_cases/document_create.py`
- ✅ **100%** - `core/use_cases/document_get.py`
- ✅ **100%** - `core/use_cases/document_list.py`
- ✅ **96%** - `core/use_cases/document.py`
- ✅ **91%** - `core/ports/output/logger.py`
- ✅ **74%** - `core/ports/input/document_service.py` (interface)
- ✅ **74%** - `core/ports/output/document_repository.py` (interface)
- ⚠️ **0%** - `core/domain/exceptions.py` (non utilisé actuellement)

## Détails des tests par module

### test_document_entity.py (13 tests)
Tests pour l'entité de domaine `DocumentEntity`:
- Génération automatique d'UUID
- UUID fourni manuellement
- Égalité/inégalité d'entités
- Caractères spéciaux et unicode
- Validation du dataclass

### test_document_create_usecase.py (15 tests)
Tests pour le cas d'usage de création:
- Création valide d'ingrédients
- Validation des noms (vide, trop long, whitespace)
- Idempotence (création de doublons)
- Trim automatique des espaces
- Logs appropriés (info, error, warning)
- Cas limites (200 caractères, unicode)

### test_document_get_usecase.py (15 tests)
Tests pour le cas d'usage de récupération:
- Recherche par nom (trouvé/non trouvé)
- Recherche par UUID (trouvé/non trouvé)
- Vérification d'existence
- Sensibilité à la casse
- Caractères spéciaux et unicode
- Logs de debug appropriés

### test_document_list_usecase.py (12 tests)
Tests pour le cas d'usage de listage:
- Repository vide
- Un ou plusieurs ingrédients
- Types de retour corrects
- Logs appropriés
- Données préservées
- Grands jeux de données (50 items)

### test_document_service.py (16 tests)
Tests d'intégration pour la facade `DocumentUseCases`:
- Délégation correcte vers les use cases
- Workflow complet (create → get → list)
- Gestion des erreurs de validation
- Idempotence
- Scénarios réalistes multi-opérations
- Préservation des données à travers les opérations

## Helpers de test

### InMemoryDocumentRepository

Implémentation en mémoire du port `DocumentRepository`:

```python
repository = InMemoryDocumentRepository()
repository.save(document)
found = repository.find_by_name("Tomate")
repository.clear()  # Utile pour cleanup entre tests
```

### TestLogger

Logger qui capture tous les messages en mémoire:

```python
logger = TestLogger()
logger.info("Test message")

# Assertions
assert logger.has_log_containing("Test message")
assert len(logger.get_logs_by_level(LogLevel.INFO)) == 1
logger.clear()  # Cleanup
```

## Fixtures pytest

Les fixtures sont définies dans `tests/core/conftest.py`:

- **repository**: Instance fraîche de `InMemoryDocumentRepository`
- **logger**: Instance fraîche de `TestLogger`

Utilisation:

```python
def test_example(repository, logger):
    # repository et logger sont automatiquement injectés
    use_case = CreateDocumentUseCase(repository, logger)
    # ...
```

## Bonnes pratiques

1. **Isolation des tests**: Chaque test est indépendant grâce aux fixtures
2. **Nommage descriptif**: Les noms de tests décrivent clairement le comportement testé
3. **Arrange-Act-Assert**: Structure claire en 3 parties
4. **Tests de cas limites**: Validation des bornes (0, 200 caractères, etc.)
5. **Tests de caractères spéciaux**: Unicode, apostrophes, etc.
6. **Tests de logs**: Vérification que les logs appropriés sont générés
7. **Tests d'intégration**: Scénarios complets multi-opérations

## Ajouter de nouveaux tests

Pour ajouter des tests pour un nouveau use case:

1. Créer un nouveau fichier `test_<nom_usecase>.py` dans `tests/core/`
2. Importer les fixtures nécessaires depuis conftest
3. Utiliser les helpers `InMemoryDocumentRepository` et `TestLogger`
4. Suivre la structure de test existante
5. Exécuter les tests pour vérifier la couverture

Exemple:

```python
"""
Tests for MyNewUseCase.
"""

from core.use_cases.my_new_usecase import MyNewUseCase

class TestMyNewUseCase:
    """Test suite for MyNewUseCase."""
    
    def test_something(self, repository, logger):
        """Test that something works."""
        use_case = MyNewUseCase(repository, logger)
        
        result = use_case.execute("test")
        
        assert result is not None
```

