import os
import shutil
from pathlib import Path

import streamlit as st

from viralclip_ai.config import APP_TITLE, WORK_DIR
from viralclip_ai.downloader import download_from_url
from viralclip_ai.pipeline import analyze_video, render_clip
from viralclip_ai.captions import CaptionStyle

st.set_page_config(page_title=APP_TITLE, page_icon="🎬", layout="wide")

CSS = """
<style>
.block-container {max-width: 1200px; padding-top: 2rem;}
.hero {padding: 1.2rem 1.4rem; border-radius: 20px; border: 1px solid rgba(128,128,128,.25); background: linear-gradient(135deg, rgba(125,60,255,.14), rgba(0,180,255,.10));}
.small {opacity:.72; font-size:.92rem;}
.card {padding: 1rem; border-radius: 16px; border:1px solid rgba(128,128,128,.2); margin-bottom:.8rem;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

Path(WORK_DIR).mkdir(parents=True, exist_ok=True)

st.markdown(f"<div class='hero'><h1>🎬 {APP_TITLE}</h1><p class='small'>Transforme vídeos longos em cortes de 40–60s com seleção inteligente, transcrição e legendas.</p></div>", unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Configurações")
    min_len = st.number_input("Duração mínima (s)", 30, 120, 40, 5)
    max_len = st.number_input("Duração máxima (s)", 31, 180, 60, 5)
    max_clips = st.slider("Quantidade de cortes", 1, 10, 3)
    language = st.selectbox("Idioma da fala", ["auto", "pt", "en", "es"], index=0)
    style_name = st.selectbox("Estilo de legenda", [s.value for s in CaptionStyle], index=0)
    burn = st.checkbox("Gravar legenda no vídeo", True)
    st.caption("A pontuação indica potencial de retenção; não é uma garantia de viralização.")

st.subheader("1. Envie o conteúdo")
source_type = st.radio("Fonte", ["Arquivo", "URL"], horizontal=True)
video_path = None

if source_type == "Arquivo":
    uploaded = st.file_uploader(
        "Envie MP4, MOV, MKV, WEBM ou AVI",
        type=["mp4", "mov", "mkv", "webm", "avi", "m4v"],
        max_upload_size=3072,
        help="Limite do projeto: 3 GB por arquivo. O provedor também precisa suportar esse tamanho.",
    )
    if uploaded:
        suffix = Path(uploaded.name).suffix.lower() or ".mp4"
        video_path = Path(WORK_DIR) / f"source{suffix}"
        with open(video_path, "wb") as f:
            shutil.copyfileobj(uploaded, f, length=1024 * 1024)
        st.success(f"Arquivo recebido: {uploaded.name} ({uploaded.size / (1024**3):.2f} GB)")
else:
    url = st.text_input("Cole a URL do vídeo")
    if url and st.button("Baixar vídeo", use_container_width=True):
        with st.spinner("Baixando o vídeo..."):
            try:
                video_path = Path(download_from_url(url, WORK_DIR))
                st.session_state["video_path"] = str(video_path)
                st.success("Vídeo baixado.")
            except Exception as exc:
                st.error(f"Não foi possível baixar a URL: {exc}")
    if st.session_state.get("video_path"):
        video_path = Path(st.session_state["video_path"])

if video_path and video_path.exists():
    st.subheader("2. Encontrar cortes com potencial viral")
    if st.button("🚀 Analisar vídeo", type="primary", use_container_width=True):
        with st.spinner("Extraindo áudio, transcrevendo e calculando os melhores momentos..."):
            try:
                result = analyze_video(str(video_path), min_len, max_len, max_clips, language)
                st.session_state["analysis"] = result
                st.success(f"Encontramos {len(result['clips'])} cortes candidatos.")
            except Exception as exc:
                st.exception(exc)

analysis = st.session_state.get("analysis")
if analysis:
    st.subheader("3. Escolha e exporte")
    for idx, clip in enumerate(analysis["clips"]):
        with st.container(border=True):
            c1, c2, c3 = st.columns([1.2, 2.8, 1])
            with c1:
                st.metric("Score", f"{clip['score']:.0f}/100")
            with c2:
                st.markdown(f"**Corte {idx+1} — {clip['start']:.1f}s → {clip['end']:.1f}s**")
                st.write(clip["reason"])
                st.caption(clip["text"][:420])
            with c3:
                if st.button("Exportar", key=f"export_{idx}"):
                    with st.spinner("Renderizando..."):
                        out = render_clip(
                            source_path=str(video_path),
                            clip=clip,
                            output_dir=WORK_DIR,
                            style=style_name,
                            burn_captions=burn,
                        )
                        st.session_state[f"output_{idx}"] = out
        output = st.session_state.get(f"output_{idx}")
        if output and Path(output).exists():
            with open(output, "rb") as f:
                st.download_button("⬇️ Baixar MP4", f, file_name=Path(output).name, mime="video/mp4", key=f"download_{idx}")

st.divider()
st.caption("Uso responsável: baixe e edite apenas conteúdos que você tenha autorização para utilizar.")
