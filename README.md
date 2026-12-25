<h1><img src="./assets/profile/manthan.svg" width="100%" alt="Manthan Mittal · AI/ML Engineer"></h1>

<p align="center">
  <a href="https://manthanmittal.in"><strong>Portfolio</strong></a> &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/manthanmittal29/"><strong>LinkedIn</strong></a> &nbsp;·&nbsp;
  <a href="https://orcid.org/0009-0005-1735-4555"><strong>ORCID</strong></a> &nbsp;·&nbsp;
  <a href="mailto:manthanmittal93@gmail.com"><strong>Email</strong></a>
</p>

I’m an **AI/ML engineer** with an MSc in Artificial Intelligence from the University of Essex. I build tools that make live conversations searchable. I also use sensor data to spot when industrial equipment starts losing efficiency.

## Speech and retrieval

### <img align="right" width="17%" src="./assets/profile/roxi.svg" alt=""> [Roxi](https://github.com/manthan-works/Roxi-a-real-time-AI-meeting-copilot)

Roxi transcribes both sides of a call on macOS and captures action items in real time. To answer a question, it searches meeting transcripts and uploaded documents in parallel, then combines the results by rank.

`Rust` `Tauri` `LangGraph` `Qdrant` &nbsp; [Architecture](https://github.com/manthan-works/Roxi-a-real-time-AI-meeting-copilot/blob/main/docs/assets/roxi-architecture.svg) · [Retrieval code](https://github.com/manthan-works/Roxi-a-real-time-AI-meeting-copilot/tree/main/chatbot/src/application/retrieval)

### <img align="right" width="17%" src="./assets/profile/forecast.svg" alt=""> [Voice forecasting](https://github.com/manthan-works/longitudinal-voice-forecasting)

Can ten seconds of speech predict how someone’s pitch will change over five years? On **28 held-out speakers**, my acoustic baseline had a mean absolute error of **2.960 semitones**. Adding frozen WavLM embeddings gave a similar error of **2.973 semitones**.

`Python` `WavLM` `VoxKnesset` &nbsp; [Notebook](https://github.com/manthan-works/longitudinal-voice-forecasting/blob/main/voice_forecasting.ipynb) · [Results](https://github.com/manthan-works/longitudinal-voice-forecasting/tree/main/figures/voxknesset-b1447db)

## Prediction and recommendation

### <img align="right" width="17%" src="./assets/profile/predict.svg" alt=""> [PredictML Studio](https://github.com/manthan-works/PredictML-Studio)

PredictML Studio lets you compare five model families on tabular data. You can use SHAP to see which features matter across the dataset and how they shaped a single prediction.

`scikit-learn` `FastAPI` `React` &nbsp; [Training pipeline](https://github.com/manthan-works/PredictML-Studio/blob/main/backend/app/services/training_service.py) · [SHAP implementation](https://github.com/manthan-works/PredictML-Studio/blob/main/backend/app/services/explainability_service.py)

### <img align="right" width="17%" src="./assets/profile/graph.svg" alt=""> [Recengine](https://github.com/manthan-works/Recengine)

I designed a recommender for people with very little interaction history. It combines collaborative filtering with graph neural networks, then uses a language model to explain why an item ranked highly.

`Cold start` `Graph neural networks` &nbsp; [Architecture diagram](https://github.com/manthan-works/Recengine/blob/main/assets/recommender-architecture.svg)
