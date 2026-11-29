# Stage 09 — Voice conversion comparison
Owner feedback: V4 (Demucs + OmniVoice) had closer timbre and no audible noise, but unacceptable fragmented articulation. V5 (MDX + VoxCPM2) sounded much like rejected V3. Neither accepted.
New approach: separate natural Polish articulation from tone-color conversion. OpenVoice V2 upstream revision 74a1d147b17a8c3092dd5430504bd83ef6c7eb23, official converter checkpoint SHA256 9652c27e92b6b2a91632590ac9962ef7ae2b712e5c5b7f4c34ec55ee2b37ab9e, config SHA256 9dfff60350b8c63f2c664efd92a61b2516efb22671466960f0e5dfebd881fa47.
Source for both: original natural text-designed Polish Aurora audition, SHA256 20a13c7abe590707567c7234918367d26870fb8174b61c9853d23629c4038d49. No new text synthesis or explicit pitch adjustment.
- V6: Demucs/mild 8–18 s reference, OpenVoice converter output local/agents/vox/A/candidates/openvoice-v2-08-18-v1.wav; 5.12 s, 22050 Hz, SHA256 f2d8687d680c4756e8fc2980f23b92878c11127a258fb54ce22fb8c5645923fc, exit 0.
- V7: MDX 8–18 s reference, same source and settings, local/agents/vox/A/candidates/openvoice-v2-mdx-08-18-v1.wav; 5.12 s, 22050 Hz, SHA256 0f5bdbaad439f19a8b7233832dd698a1cf20e2855fd344e1165b50be743a2eb6, exit 0.
- Direct official converter model inference on CPU, strict checkpoint state loading with weights_only=True. No separate watermark stage included in experimental output; explicitly synthetic local audition only.
- Initial two Unreal instances caused ~2.3 GiB free memory. Rechecked before inference: ~20 GiB available; both passed 4 GiB guard. No user process terminated.
- No audio uploaded or previous audition overwritten. Actual conversion verified. Subjective speech naturalness, residual noise and similarity await owner listening; no production activation.
