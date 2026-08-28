# 🎬 ViralClip AI

Aplicação Streamlit para transformar vídeos longos em cortes de 40–60 segundos com:

- upload de vídeo via interface;
- entrada por URL usando `yt-dlp`;
- transcrição automática com Faster-Whisper;
- ranking de trechos por sinais de gancho, curiosidade, perguntas, palavras de impacto e densidade de fala;
- geração de cortes em MP4;
- legendas ASS queimadas no vídeo;
- quatro estilos iniciais de legenda;
- configuração de upload até 3 GB no Streamlit.

> **Importante:** a pontuação é uma estimativa de potencial de retenção. Para chamar algo de “viral”, seria preciso incorporar métricas reais de desempenho da plataforma.

## Estrutura

```text
viralclip_ai/
├── app.py
├── requirements.txt
├── Dockerfile
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
└── viralclip_ai/
    ├── __init__.py
    ├── captions.py
    ├── config.py
    ├── downloader.py
    ├── media.py
    ├── pipeline.py
    ├── scoring.py
    └── transcription.py
```

## Rodar no computador

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Colocar no GitHub pelo celular

1. Abra o GitHub no navegador do celular e entre na sua conta.
2. Crie um repositório novo, por exemplo `viralclip-ai`.
3. No repositório, toque em **Add file → Upload files**.
4. Envie todos os arquivos desta pasta, mantendo a pasta `.streamlit` e a pasta `viralclip_ai`.
5. Faça o commit.
6. Para publicar usando Streamlit Community Cloud, conecte o GitHub e selecione o repositório.
7. Escolha `app.py` como arquivo principal e publique.

## Arquivos muito grandes

O projeto deixa `server.maxUploadSize = 3072`, ou 3 GB. Isso controla o limite configurável do `st.file_uploader`, mas não garante que o serviço de hospedagem, proxy, memória RAM ou armazenamento temporário aceite um arquivo desse tamanho.

Para uma versão realmente profissional de 2 GB+, o próximo passo recomendado é trocar o upload direto do Streamlit por **upload em partes para S3/R2/Supabase Storage**, enquanto o Streamlit continua sendo a interface.

## Próximas evoluções

1. Gerador de cortes com visão + áudio + texto.
2. Formato vertical 9:16 com enquadramento automático de rosto.
3. Legendas palavra por palavra com destaque cinético.
4. Editor de legenda na própria página.
5. Presets de estilo inspirados em Shorts/Reels/TikTok.
6. Fila de processamento para vários vídeos.
7. Storage externo e upload resumível para vídeos de vários GB.
8. Histórico e projetos por usuário.
