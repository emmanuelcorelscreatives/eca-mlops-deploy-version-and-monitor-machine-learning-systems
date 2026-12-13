# MLOps: Deploy, Version and Monitor Machine-Learning Systems

Emmanuel Corels Academy

Build one coherent MLOps project over 14 hours of video instruction: a versioned prediction service with reproducible experiments, staged promotion, monitoring, and tested rollback. You’ll work from a supplied tabular model rather than select a new algorithm. Guided builds show each part of the workflow; challenge-and-review lessons help you diagnose failures and retain evidence for your final submission. Independent practice and project work are additional to the video time. The course uses a documented, tested tool and version combination; hosted features depend on access and licensing, and any substitute simulation is identified as simulation rather than live deployment evidence.

## Start from the ZIP or a Git checkout

- **ZIP:** Download the course repository ZIP from your course materials and extract it to a writable folder. Open the extracted folder containing this `README.md`, `modules/`, and `LOCAL-LABS.md`; do not work inside the ZIP. Git is not needed for this route.
- **Git:** If you have Git and access to the course repository, use `git clone <course-repository-url>` (replace the placeholder with the supplied URL), then enter the cloned folder containing this `README.md`. Use the revision supplied for the course if one is specified.

From either copy, open the [local lab guide](LOCAL-LABS.md) or a lesson below. Run commands in the directory specified by that lesson, not automatically from the repository root. If the lesson supplies a `practice/` folder, copy the whole folder to a fresh writable workspace before running it; when a handout supplies marked file sections, assemble those files first.

### Ubuntu prerequisite for virtual environments

Before any `-m venv` step, check the interpreter named in the lesson. For Ubuntu 24.04's distro Python 3.12 (`python3`), have an administrator provision `python3-venv` (Ubuntu's default-Python package) or `python3.12-venv` for that interpreter. If creation fails with `ensurepip is not available`, stop and have the matching support provisioned. Then create the virtual environment in a fresh workspace as your normal user. Do not continue with a partly created environment or install lesson dependencies into system Python.

Some lesson handouts explicitly use Python 3.11. The Python 3.12 venv package does not supply Python 3.11 or its venv support; use a separately provisioned Python 3.11 with matching venv support for those instructions. On Ubuntu, where a local guide uses `python` before activation, use `python3` if `python` is not available and the lesson does not pin another interpreter. Standard-library exercises do not require creating a virtual environment.

## Using these materials

Work through the modules in order. Each lesson page identifies its objective and supplied resources. Read setup instructions in each resource before running commands; examples can be lesson-specific rather than parts of one runnable application. Use an isolated practice environment and synthetic data, not production credentials or systems. Cloud and hosted-service exercises may incur charges; review prerequisites and cleanup instructions first.

Expected results in exercises are expectations, not a claim that a test was executed on your machine. Retain your observations and compare them with the stated checks.

## Runnable local practice

Start with the [local lab guide](LOCAL-LABS.md) for ready-to-copy files, commands,
expected evidence, and challenge solutions. The [capstone practice](modules/09/lessons/48-guided-build-capstone-controlled-model-update/practice/capstone.py)
connects versioning, candidate service checks, approval, monitoring, and rollback
using one maintenance-review contract. Earlier guided examples teach individual
skills on separate datasets; their artifacts are not interchangeable.

## Curriculum

### 1. Opening orientation

- [1. Course Introduction and Landing-Page Video](modules/01/lessons/01-course-introduction-and-landing-page-video/README.md)

### 2. Operational model contract

- [2. Prediction use case](modules/02/lessons/02-prediction-use-case/README.md)
- [3. Input and output schemas](modules/02/lessons/03-input-and-output-schemas/README.md)
- [4. Risk and approval](modules/02/lessons/04-risk-and-approval/README.md)
- [5. Environment setup](modules/02/lessons/05-environment-setup/README.md)
- [6. Guided build: Operational model contract](modules/02/lessons/06-guided-build-operational-model-contract/README.md)
- [7. Challenge and review: Operational model contract](modules/02/lessons/07-challenge-and-review-operational-model-contract/README.md)

### 3. Experiment and artifact tracking

- [8. Run tracking](modules/03/lessons/08-run-tracking/README.md)
- [9. Model packaging](modules/03/lessons/09-model-packaging/README.md)
- [10. Artifact signatures](modules/03/lessons/10-artifact-signatures/README.md)
- [11. Registry workflow](modules/03/lessons/11-registry-workflow/README.md)
- [12. Guided build: Experiment and artifact tracking](modules/03/lessons/12-guided-build-experiment-and-artifact-tracking/README.md)
- [13. Challenge and review: Experiment and artifact tracking](modules/03/lessons/13-challenge-and-review-experiment-and-artifact-tracking/README.md)

### 4. Data and model versioning

- [14. Data snapshots](modules/04/lessons/14-data-snapshots/README.md)
- [15. Feature lineage](modules/04/lessons/15-feature-lineage/README.md)
- [16. Reproducibility](modules/04/lessons/16-reproducibility/README.md)
- [17. Retention](modules/04/lessons/17-retention/README.md)
- [18. Guided build: Data and model versioning](modules/04/lessons/18-guided-build-data-and-model-versioning/README.md)
- [19. Challenge and review: Data and model versioning](modules/04/lessons/19-challenge-and-review-data-and-model-versioning/README.md)

### 5. Prediction service and tests

- [20. Serving boundary](modules/05/lessons/20-serving-boundary/README.md)
- [21. Unit and contract tests](modules/05/lessons/21-unit-and-contract-tests/README.md)
- [22. Performance tests](modules/05/lessons/22-performance-tests/README.md)
- [23. Failure behavior](modules/05/lessons/23-failure-behavior/README.md)
- [24. Guided build: Prediction service and tests](modules/05/lessons/24-guided-build-prediction-service-and-tests/README.md)
- [25. Challenge and review: Prediction service and tests](modules/05/lessons/25-challenge-and-review-prediction-service-and-tests/README.md)

### 6. CI and controlled promotion

- [26. Pipeline checks](modules/06/lessons/26-pipeline-checks/README.md)
- [27. Evaluation gates](modules/06/lessons/27-evaluation-gates/README.md)
- [28. Staged release](modules/06/lessons/28-staged-release/README.md)
- [29. Approval evidence](modules/06/lessons/29-approval-evidence/README.md)
- [30. Guided build: CI and controlled promotion](modules/06/lessons/30-guided-build-ci-and-controlled-promotion/README.md)
- [31. Challenge and review: CI and controlled promotion](modules/06/lessons/31-challenge-and-review-ci-and-controlled-promotion/README.md)

### 7. Monitoring and drift

- [32. Service indicators](modules/07/lessons/32-service-indicators/README.md)
- [33. Input drift](modules/07/lessons/33-input-drift/README.md)
- [34. Outcome monitoring](modules/07/lessons/34-outcome-monitoring/README.md)
- [35. Alert ownership](modules/07/lessons/35-alert-ownership/README.md)
- [36. Guided build: Monitoring and drift](modules/07/lessons/36-guided-build-monitoring-and-drift/README.md)
- [37. Challenge and review: Monitoring and drift](modules/07/lessons/37-challenge-and-review-monitoring-and-drift/README.md)

### 8. Rollback and incident response

- [38. Version routing](modules/08/lessons/38-version-routing/README.md)
- [39. Rollback](modules/08/lessons/39-rollback/README.md)
- [40. Data incidents](modules/08/lessons/40-data-incidents/README.md)
- [41. Retraining triggers](modules/08/lessons/41-retraining-triggers/README.md)
- [42. Guided build: Rollback and incident response](modules/08/lessons/42-guided-build-rollback-and-incident-response/README.md)
- [43. Challenge and review: Rollback and incident response](modules/08/lessons/43-challenge-and-review-rollback-and-incident-response/README.md)

### 9. Capstone controlled model update

- [44. Candidate assessment](modules/09/lessons/44-candidate-assessment/README.md)
- [45. Release exercise](modules/09/lessons/45-release-exercise/README.md)
- [46. Monitoring review](modules/09/lessons/46-monitoring-review/README.md)
- [47. Handover](modules/09/lessons/47-handover/README.md)
- [48. Guided build: Capstone controlled model update](modules/09/lessons/48-guided-build-capstone-controlled-model-update/README.md)
- [49. Challenge and review: Capstone controlled model update](modules/09/lessons/49-challenge-and-review-capstone-controlled-model-update/README.md)
