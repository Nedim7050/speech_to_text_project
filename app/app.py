import os
import tempfile
import numpy as np
import streamlit as st
import joblib
import librosa

# -------------------------
# Page config (modern)
# -------------------------
st.set_page_config(
    page_title="Speech-to-Text Mini Demo",
    page_icon="🎙️",
    layout="wide"
)

# -------------------------
# Small CSS for modern look
# -------------------------
st.markdown("""
<style>
/* Main padding */
.block-container {padding-top: 2rem; padding-bottom: 2rem;}

/* Cards */
.card {
  border: 1px solid rgba(255,255,255,0.10);
  border-radius: 18px;
  padding: 18px;
  background: rgba(255,255,255,0.04);
}

/* Title gradient */
h1 {
  background: linear-gradient(90deg, #7c3aed, #06b6d4);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

/* Buttons */
.stButton button {
  border-radius: 12px;
  padding: 0.6rem 1rem;
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# Paths
# -------------------------
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "speech_svm.joblib")

LABELS = ["go", "down", "left", "house"]  # tes classes

# -------------------------
# Feature extraction (same as training)
# -------------------------
def extract_mfcc(file_path, n_mfcc=13):
    audio, sr = librosa.load(file_path, sr=None)
    mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=n_mfcc)
    return np.mean(mfcc.T, axis=0)

@st.cache_resource
def load_model():
    if not os.path.isfile(MODEL_PATH):
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    return joblib.load(MODEL_PATH)

def predict_wav(model, wav_path):
    feat = extract_mfcc(wav_path).reshape(1, -1)
    pred = model.predict(feat)[0]

    proba = None
    if hasattr(model, "predict_proba"):
        try:
            proba = model.predict_proba(feat)[0]
        except Exception:
            proba = None
    return pred, proba

# -------------------------
# Header
# -------------------------
st.title("🎙️ Speech Commands — Reconnaissance vocale (Demo)")
st.write("Charge un fichier **.wav** et le modèle prédit le mot parmi : **go / down / left / house**.")

# -------------------------
# Sidebar
# -------------------------
with st.sidebar:
    st.markdown("## ⚙️ Réglages")
    st.caption("Tu peux ajuster quelques options d’affichage.")
    show_wave = st.checkbox("Afficher la waveform", value=True)
    show_probs = st.checkbox("Afficher les probabilités", value=True)

    st.markdown("---")
    st.markdown("## 📌 Infos modèle")
    st.code(f"Model: {MODEL_PATH}", language="text")
    st.caption("Astuce: si tu veux des probabilités, entraîne avec `probability=True`.")

# -------------------------
# Layout
# -------------------------
col_left, col_right = st.columns([1.05, 0.95], gap="large")

with col_left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("1) Upload audio")
    uploaded = st.file_uploader("Choisir un fichier WAV", type=["wav"])

    st.markdown("**Ou** utilise un exemple du dataset (optionnel) :")
    use_example = st.checkbox("Utiliser un exemple (si dataset dispo)", value=False)

    example_label = st.selectbox("Classe exemple", LABELS, index=0, disabled=not use_example)
    st.markdown("</div>", unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("2) Résultat")
    result_placeholder = st.empty()
    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Load model
# -------------------------
try:
    model = load_model()
except Exception as e:
    st.error(f"Impossible de charger le modèle. Détail: {e}")
    st.stop()

# -------------------------
# Choose audio source
# -------------------------
wav_path = None
true_label = None

DATASET_ROOT = os.path.join(PROJECT_ROOT, "data", "archive text to speech(1)")

if use_example:
    # pick the first wav from selected label folder
    folder = os.path.join(DATASET_ROOT, example_label)
    if not os.path.isdir(folder):
        st.warning(f"Dataset folder not found: {folder}")
    else:
        wav_files = [f for f in os.listdir(folder) if f.lower().endswith(".wav")]
        if not wav_files:
            st.warning(f"No .wav files in: {folder}")
        else:
            true_label = example_label
            wav_path = os.path.join(folder, wav_files[0])

if uploaded is not None:
    # save uploaded file to a temp path
    suffix = os.path.splitext(uploaded.name)[-1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.read())
        wav_path = tmp.name

# -------------------------
# Predict
# -------------------------
if wav_path:
    st.audio(wav_path)

    with st.spinner("Analyse audio + prédiction..."):
        pred, proba = predict_wav(model, wav_path)

    with col_right:
        result_placeholder.empty()
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("✅ Prédiction")

        if true_label:
            st.caption(f"Vrai label (exemple dataset) : **{true_label}**")

        st.markdown(f"### 🎯 Mot prédit : **{pred}**")

        # Probas
        if show_probs and proba is not None:
            st.markdown("#### 🔎 Probabilités")
            # sorted
            pairs = sorted(zip(model.classes_, proba), key=lambda x: -x[1])
            for lab, p in pairs:
                st.write(f"**{lab}**")
                st.progress(float(p))
                st.caption(f"{p:.3f}")
        elif show_probs and proba is None:
            st.info("Probabilités non disponibles. Réentraîne avec `SVC(probability=True)` pour activer predict_proba.")

        st.markdown("</div>", unsafe_allow_html=True)

    # Waveform
    if show_wave:
        import matplotlib.pyplot as plt
        y, sr = librosa.load(wav_path, sr=None)
        st.markdown("### 📈 Waveform")
        fig = plt.figure()
        plt.plot(y)
        plt.title("Waveform")
        plt.xlabel("Samples")
        plt.ylabel("Amplitude")
        st.pyplot(fig)

else:
    with col_right:
        result_placeholder.info("Charge un fichier .wav ou active un exemple pour voir la prédiction.")
