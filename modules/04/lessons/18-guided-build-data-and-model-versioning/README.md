# 18. Guided build: Data and model versioning

[Course index](../../../../README.md)

## Learning objective

Create a training and artifact manifest sufficient for a documented rebuild comparison.

## Materials

- [Example snapshot and lineage](resources/01-Example-snapshot-and-lineage.txt) — Small, inspectable training snapshot and its feature-lineage reference.
- [Example training script](resources/02-Example-training-script.txt) — A runnable, standard-library regression baseline that writes a deterministic artifact.
- [Manifest and rebuild workflow](resources/03-Manifest-and-rebuild-workflow.txt) — Generate a baseline manifest, verify its recorded inputs, rebuild to a separate artifact, and write observed comparison evidence.
- [Run and inspect the example](resources/04-Run-and-inspect-the-example.txt) — Follow the demonstration without substituting assumed results for generated evidence.

## Runnable local practice

Follow [Versioning and deterministic rebuild](../../../../LOCAL-LABS.md#versioning-and-deterministic-rebuild) for setup, expected results, and checks.

## Check your understanding

Your manifest connects the artifact to the inputs needed for comparison.

## Next lesson

Next, test whether a changed input invalidates that comparison.
