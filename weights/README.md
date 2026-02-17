Do NOT commit large model weights to the repository.

Place your trained YOLO `.pt` file in this directory (example name: `rec_cir-best.pt`).

Options:
- Use Git LFS to store `.pt` files in the repo.
- Upload weights as a GitHub release asset or host externally and update `config.py`.

Example (Git LFS):
  git lfs install
  git lfs track "*.pt"
  git add .gitattributes
  git commit -m "track weights with LFS"
