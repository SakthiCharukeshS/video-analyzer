# Lecture notes

## Chapters

- [00:00](https://www.youtube.com/watch?v=w073xC1JBos&t=0s) Introduction to Machine Learning
- [01:11](https://www.youtube.com/watch?v=w073xC1JBos&t=71s) Data Representation and Data Cleaning
- [02:56](https://www.youtube.com/watch?v=w073xC1JBos&t=176s) Models, Training, and Optimization
- [08:00](https://www.youtube.com/watch?v=w073xC1JBos&t=480s) Supervised Learning and Model Evaluation
- [09:51](https://www.youtube.com/watch?v=w073xC1JBos&t=591s) Classic ML Algorithms and Generalization
- [12:03](https://www.youtube.com/watch?v=w073xC1JBos&t=723s) Unsupervised and Self-Supervised Learning
- [13:38](https://www.youtube.com/watch?v=w073xC1JBos&t=818s) Neural Networks and Deep Learning
- [17:46](https://www.youtube.com/watch?v=w073xC1JBos&t=1066s) Processing Language: Embeddings to Transformers
- [20:56](https://www.youtube.com/watch?v=w073xC1JBos&t=1256s) Large Language Models and Reinforcement Learning
- [24:54](https://www.youtube.com/watch?v=w073xC1JBos&t=1494s) Generative Models, Multimodal AI, and Inference Optimization

## Key terms

- **Machine Learning**: An approach where a computer learns patterns and rules directly from example data rather than relying on handwritten if-then rules.
- **Gradient Descent**: An optimization algorithm that calculates the direction of steepest error increase (gradient) and takes steps in the opposite direction to minimize the loss function.
- **Overfitting**: A condition where a model memorizes the training data too specifically, achieving high training performance but failing to generalize to new, unseen data.
- **Convolutional Neural Network (CNN)**: A neural network architecture that uses sliding matrix filters to scan inputs and detect spatial features such as edges, textures, and shapes.
- **Transformer**: A deep learning architecture that processes all tokens simultaneously using self-attention mechanisms to weigh relationships between all tokens in parallel.
- **Quantization**: A model optimization technique that converts parameters from high bit precision (such as 16-bit) to lower bit precision (such as 8-bit or 4-bit) to reduce memory usage and increase inference speed.

## Study notes

### Foundations of Machine Learning and Data
- [00:13](https://www.youtube.com/watch?v=w073xC1JBos&t=13s) In traditional programming, developers write explicit logic rules ("if this, do that"); machine learning reverses this by taking examples and known answers to let the system determine the underlying rules automatically.
- [00:49](https://www.youtube.com/watch?v=w073xC1JBos&t=49s) Artificial Intelligence (AI) serves as the broad umbrella for any intelligent computer behavior; Machine Learning (ML) is the subset learning from data; Deep Learning (DL) is ML utilizing deep neural networks.
- [01:11](https://www.youtube.com/watch?v=w073xC1JBos&t=71s) Datasets are structured tables where rows represent individual samples and columns represent measurable features. The prediction target is termed the label.
- [01:36](https://www.youtube.com/watch?v=w073xC1JBos&t=96s) Data cleaning addresses real-world issues such as missing entries, typos, and outliers to prevent "garbage in, garbage out."
- [01:51](https://www.youtube.com/watch?v=w073xC1JBos&t=111s) Computers process only numbers:
  - Images convert to grids of pixels, with each pixel holding RGB values between 0 and 255.
  - Audio translates into numerical lists recording air pressure measurements tens of thousands of times per second (e.g., 44,100 samples/sec for CD quality).
  - Categorical variables are converted via one-hot encoding, where the active category receives a 1 and all others receive 0.
- [02:23](https://www.youtube.com/watch?v=w073xC1JBos&t=143s) Data structures scale mathematically:
  - Scalar: single number.
  - Vector: 1D list of numbers.
  - Matrix: 2D numerical grid.
  - Tensor: multidimensional numerical array (3D or higher).
- [02:36](https://www.youtube.com/watch?v=w073xC1JBos&t=156s) A sample's feature vector represents a coordinate point in high-dimensional space; ML algorithms identify patterns and groupings among these spatial points.

### Model Mechanics and Optimization
- [03:00](https://www.youtube.com/watch?v=w073xC1JBos&t=180s) A model acts as a mathematical function f(x) converting inputs into output predictions.
- [03:07](https://www.youtube.com/watch?v=w073xC1JBos&t=187s) Parameters are internal adjustable values (weights and biases). Training is the adjustment of parameters to minimize error; inference is the deployment of the trained model to generate predictions.
- [03:20](https://www.youtube.com/watch?v=w073xC1JBos&t=200s) Linear regression models continuous relationships using the straight-line equation:
  `y = w * x + b`
  where `w` is the weight (slope) and `b` is the bias (vertical offset).
- [03:38](https://www.youtube.com/watch?v=w073xC1JBos&t=218s) Loss functions quantify prediction error. Mean Squared Error (MSE) squares the difference between predicted and actual values (penalizing large errors heavily and eliminating negative signs), then calculates the mean across samples.
- [06:12](https://www.youtube.com/watch?v=w073xC1JBos&t=372s) Optimization navigates a high-dimensional loss landscape to locate minimum error:
  - The gradient vector indicates the path of steepest ascent.
  - Gradient descent takes small iterative steps in the opposite direction of the gradient.
- [06:47](https://www.youtube.com/watch?v=w073xC1JBos&t=407s) The learning rate controls step magnitude:
  - Too small: excessively slow convergence.
  - Too large: overshoots the minimum, oscillates, and causes loss values to become NaN ("Not a Number").
- [07:07](https://www.youtube.com/watch?v=w073xC1JBos&t=427s) Stochastic Gradient Descent (SGD) computes gradients on randomly sampled mini-batches rather than the full dataset, speeding up computation and adding noise that helps escape local minima.
- [07:28](https://www.youtube.com/watch?v=w073xC1JBos&t=448s) One epoch corresponds to a single complete pass through the entire training dataset.
- [07:33](https://www.youtube.com/watch?v=w073xC1JBos&t=453s) The Adam optimizer incorporates momentum to push past small bumps and adjusts adaptive step sizes individually for each parameter.
- [07:44](https://www.youtube.com/watch?v=w073xC1JBos&t=464s) Hyperparameters are external configuration settings (learning rate, batch size, epoch count) configured manually by engineers rather than learned during training.

### Supervised Learning and Model Evaluation
- [08:00](https://www.youtube.com/watch?v=w073xC1JBos&t=480s) Supervised learning trains models on labeled inputs and targets, split into two main problem types:
  - Regression: predicting continuous numerical values (e.g., house price).
  - Classification: assigning inputs to discrete categories (e.g., spam vs. not spam).
- [08:16](https://www.youtube.com/watch?v=w073xC1JBos&t=496s) Classification techniques:
  - Logistic Regression: passes a linear combination through an S-shaped sigmoid function to output a probability between 0 and 1.
  - Softmax: normalizes raw logit scores across multiple classes into a probability distribution summing to 100%.
  - Cross-Entropy Loss: penalizes incorrect predictions proportionally to the model's confidence in the wrong answer.
- [09:02](https://www.youtube.com/watch?v=w073xC1JBos&t=542s) Model evaluation metrics:
  - Accuracy can be misleading under severe class imbalance (e.g., predicting 99.9% non-fraud blindly).
  - Confusion Matrix tracks four outcomes: True Positives (TP), True Negatives (TN), False Positives (FP), and False Negatives (FN).
  - Precision: `TP / (TP + FP)` (proportion of positive flags that are correct).
  - Recall: `TP / (TP + FN)` (proportion of actual positive cases detected).
  - F1 Score: harmonic mean combining precision and recall into a single score.

### Classic ML Algorithms, Overfitting, and Ensembles
- [09:58](https://www.youtube.com/watch?v=w073xC1JBos&t=598s) K-Nearest Neighbors (KNN): assigns labels based on majority vote among the k closest training points; requires no initial training phase but is slow during inference.
- [10:14](https://www.youtube.com/watch?v=w073xC1JBos&t=614s) Decision Trees: split data hierarchically by selecting feature questions that produce the cleanest splits; susceptible to severe overfitting if grown too deep.
- [10:41](https://www.youtube.com/watch?v=w073xC1JBos&t=641s) Generalization challenges:
  - Overfitting: model memorizes training samples and fails on novel data (high variance).
  - Underfitting: model is too simplistic to capture the underlying pattern (high bias).
  - Bias-Variance Tradeoff: balancing model flexibility to achieve optimal generalization.
- [10:56](https://www.youtube.com/watch?v=w073xC1JBos&t=656s) Dataset splitting prevents evaluation bias:
  - Training set: used to fit model parameters.
  - Validation set: used to tune hyperparameters and check generalization.
  - Test set: held out and evaluated only once at the end.
- [11:30](https://www.youtube.com/watch?v=w073xC1JBos&t=690s) Ensemble methods combine multiple models:
  - Random Forest: trains hundreds of decision trees on random subsets of data and features, taking an ensemble vote to cancel out individual errors.
  - Gradient Boosting (e.g., XGBoost): builds decision trees sequentially, with each new tree trained to correct the residual errors of the preceding trees; often outperforms deep learning on structured tabular/spreadsheet data.

### Unsupervised and Self-Supervised Learning
- [12:03](https://www.youtube.com/watch?v=w073xC1JBos&t=723s) Unsupervised learning operates without predefined labels to discover hidden structures in data.
- [12:17](https://www.youtube.com/watch?v=w073xC1JBos&t=737s) K-Means Clustering: initializes k random centroids, assigns each data point to its nearest centroid, recalculates centroids based on point averages, and repeats until convergence.
- [12:35](https://www.youtube.com/watch?v=w073xC1JBos&t=755s) Anomaly Detection: identifies outliers that do not conform to discovered clusters (e.g., unusual credit card transaction locations).
- [12:44](https://www.youtube.com/watch?v=w073xC1JBos&t=764s) Principal Component Analysis (PCA): reduces dimensionality by identifying directions of maximum variance and projecting data onto fewer axes while retaining core information.
- [12:59](https://www.youtube.com/watch?v=w073xC1JBos&t=779s) Self-Supervised Learning: automatically generates supervisory labels directly from unlabeled raw data (e.g., masking words in text and training the network to predict the hidden words).

### Neural Networks and Deep Learning Architecture
- [13:38](https://www.youtube.com/watch?v=w073xC1JBos&t=818s) Artificial Neural Networks loosely mimic biological neural connections.
- [13:45](https://www.youtube.com/watch?v=w073xC1JBos&t=825s) The basic unit is the perceptron: calculates `activation(w * x + b)`.
- [14:00](https://www.youtube.com/watch?v=w073xC1JBos&t=840s) Deep networks organize neurons into an input layer, multiple hidden layers, and an output layer.
- [14:13](https://www.youtube.com/watch?v=w073xC1JBos&t=853s) Non-linear activation functions prevent multilayer networks from collapsing mathematically into a single linear transformation:
  - ReLU (Rectified Linear Unit): returns 0 for negative inputs and keeps positive values unchanged (`f(x) = max(0, x)`).
  - Universal Approximation Theorem: neural networks with non-linear activations can approximate arbitrary continuous functions given sufficient neurons.
- [14:43](https://www.youtube.com/watch?v=w073xC1JBos&t=883s) Training passes:
  - Forward Pass: inputs propagate forward through layers to compute outputs and the final loss value.
  - Backpropagation: calculates gradients of the loss with respect to every weight using the calculus chain rule, propagating errors backward layer by layer.
- [15:10](https://www.youtube.com/watch?v=w073xC1JBos&t=910s) Deep network training challenges:
  - Vanishing Gradients: gradients diminish exponentially toward zero in early layers.
  - Exploding Gradients: gradients scale out of control.
  - Mitigations: normalization layers and residual (skip) connections that allow gradient signals to bypass layers directly.
- [15:37](https://www.youtube.com/watch?v=w073xC1JBos&t=937s) Regularization techniques to reduce overfitting:
  - L1 / L2 Regularization: penalizes large weight magnitudes in the loss function.
  - Dropout: randomly deactivates a subset of neurons during training to prevent co-adaptation.
  - Early Stopping: halts training once validation loss starts increasing while training loss continues to fall.

### Vision, Audio, and Natural Language Processing
- [16:05](https://www.youtube.com/watch?v=w073xC1JBos&t=965s) GPUs contain thousands of parallel processing cores optimized for matrix multiplications, driving the modern deep learning resurgence (signaled by AlexNet's victory on ImageNet in 2012).
- [17:03](https://www.youtube.com/watch?v=w073xC1JBos&t=1023s) Convolutional Neural Networks (CNNs):
  - Slide small weight filters (e.g., 3x3) across the image to produce feature maps detecting edges, textures, shapes, and complex parts.
  - Max Pooling: downsamples feature maps by retaining only the maximum value within small regions (e.g., 2x2 windows).
- [17:46](https://www.youtube.com/watch?v=w073xC1JBos&t=1066s) NLP Fundamentals:
  - Tokenization: splits text into sub-word token IDs.
  - Embeddings: maps tokens into dense, continuous vector spaces where geometric distance reflects semantic similarity (e.g., `King - Man + Woman = Queen`).
- [18:49](https://www.youtube.com/watch?v=w073xC1JBos&t=1129s) Recurrent Neural Networks (RNNs) process text sequentially, accumulating context; however, they struggle with long-range memory degradation and cannot be parallelized across GPUs.
- [19:12](https://www.youtube.com/watch?v=w073xC1JBos&t=1152s) Transformer Architecture ("Attention Is All You Need", 2017):
  - Self-Attention: computes Query (Q), Key (K), and Value (V) vectors for each token. Query-key similarity scores pass through Softmax to form attention weights over values.
  - Multi-Head Attention: runs multiple attention mechanisms in parallel to track diverse semantic relationships.
  - Positional Encodings: injects sequence order information since attention processes all tokens simultaneously.
  - Encoders (e.g., BERT): bidirectional processing suited for comprehension.
  - Decoders (e.g., GPT): autoregressive causal masking suited for generation.

### Large Language Models, Reinforcement Learning, and Inference
- [20:56](https://www.youtube.com/watch?v=w073xC1JBos&t=1256s) Large Language Models (LLMs) are scaled autoregressive transformer decoders pre-trained via self-supervised next-token prediction across vast text corpora.
- [21:44](https://www.youtube.com/watch?v=w073xC1JBos&t=1304s) Scaling Laws: loss decreases predictably as parameters, training tokens, and compute scale up.
- [22:04](https://www.youtube.com/watch?v=w073xC1JBos&t=1324s) Generation mechanics:
  - Temperature: controls sampling randomness (low = deterministic/conservative; high = diverse/risky).
  - Context Window: limit of active tokens processed simultaneously (working memory).
  - Prompt Engineering: structuring instructions, context, and examples inside the context window.
  - Hallucination: generation of incorrect or fabricated information presented with high confidence.
- [22:58](https://www.youtube.com/watch?v=w073xC1JBos&t=1378s) Alignment pipeline:
  - Base Model: raw autoregressive completion engine.
  - Instruction Tuning: supervised fine-tuning (SFT) on curated question-and-answer dialogues.
  - Reinforcement Learning from Human Feedback (RLHF): trains a reward model on human preference rankings and uses RL to optimize model outputs; susceptible to reward hacking.
  - Reasoning Models: generate internal chain-of-thought tokens prior to outputting final answers, improving accuracy through extended thinking time.
- [24:54](https://www.youtube.com/watch?v=w073xC1JBos&t=1494s) Generative models for images and audio:
  - Generative Adversarial Networks (GANs): generator network creates candidates while a discriminator network attempts to differentiate real from fake.
  - Diffusion Models: add Gaussian noise to images over successive steps until pure static is reached, then train a neural network to iteratively predict and remove the noise conditioned on text embeddings.
  - Audio LLMs: compress raw waveforms into discrete audio tokens using audio tokenizers, model them with transformers, and decode them back to sound.
  - Multimodal Models: jointly process text, image, and audio tokens within a unified architecture.
- [26:23](https://www.youtube.com/watch?v=w073xC1JBos&t=1583s) Efficient inference strategies:
  - Quantization: truncating weight bit precision (e.g., FP16 down to INT8 or INT4) to save VRAM and accelerate throughput.
  - Knowledge Distillation: training a compact student model to reproduce the output distribution of a large teacher model.
  - Low-Rank Adaptation (LoRA): freezes original model weights and trains low-rank parameter matrices on the side (<1% parameter count).
  - Retrieval-Augmented Generation (RAG): queries external vector databases to retrieve relevant document chunks and injects them into the prompt.
  - AI Agents: equip LLMs with tool access (web search, code execution, APIs) executed iteratively in feedback loops.

## Quiz

1. Why are non-linear activation functions like ReLU essential in deep neural networks?
A. They speed up GPU memory bandwidth during quantization.  
B. They prevent multilayer networks from mathematically collapsing into a single linear function.  
C. They ensure all model weights sum exactly to 100%.  
D. They convert continuous numbers into discrete one-hot vectors.  
Answer: B

2. What occurs when an excessively high learning rate is chosen during gradient descent?
A. Training becomes painfully slow and requires thousands of extra epochs.  
B. The model parameters freeze and enter a local minimum immediately.  
C. Steps overshoot the loss minimum, causing error oscillation and leading to NaN values.  
D. The model automatically switches to K-Means clustering.  
Answer: C

3. Which metric is most informative when evaluating a fraud detection model trained on heavily imbalanced data where 99.9% of transactions are legitimate?
A. Standard accuracy  
B. Precision, recall, and F1 score via a confusion matrix  
C. Mean Squared Error (MSE)  
D. Learning rate schedule  
Answer: B

4. How do Transformers address the sequential processing bottleneck of Recurrent Neural Networks (RNNs)?
A. By applying decision trees to discard unused text features.  
B. By computing attention scores between all tokens simultaneously in parallel on GPUs.  
C. By relying strictly on 3x3 convolutional sliding filters.  
D. By eliminating positional encoding from the text embeddings.  
Answer: B

5. In Low-Rank Adaptation (LoRA), how is parameter efficiency achieved during fine-tuning?
A. By training only the embedding layer while deleting all transformer blocks.  
B. By compressing the dataset through PCA before training.  
C. By freezing the original model weights and training a tiny set of auxiliary low-rank weight matrices.  
D. By converting the transformer model into an XGBoost ensemble.  
Answer: C