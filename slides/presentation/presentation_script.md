# Presentation script (English)

Read these lines in order. Each section matches one slide in `research_presentation.pptx`.

## Slide 1: title

Hello everyone. My name is Nông Văn Tình, and this is my project for Advanced Computer Vision. I want to start with one question. If an AI system looks at an image, can we protect it by cleaning the image first? And what happens if the attacker knows exactly how we clean it? I tested this with a vision-language model and two cleaning methods. One is JPEG compression. The other is a document sanitization tool called Dangerzone.

## Slide 2: why

Vision-language models are now used to describe photos, read documents, and help customers. If an attacker can change an image slightly and make the model give a chosen answer, we cannot trust what the model says. In this study, the attacker's goal is deliberately harmless. We try to force the model to say one specific word, for example a dog breed, when the picture shows something else. So this is a test of targeted output manipulation. It is not a test of every kind of prompt injection, and it does not involve harmful content.

## Slide 3: vlm

A vision-language model takes two inputs: an image and a question in text. It returns a text answer. I used LLaVA 1.5 with seven billion parameters, compressed to four bits so it fits on a free GPU. The question is always the same: what is the main object in this image, answered in one word. Inside the model, an image encoder turns the picture into tokens that the language model can read. The key point for us is simple. Every pixel can influence the answer.

## Slide 4: adv

This is a real example from the experiments. On the left is the original image of a tench, a fish. The model answers "fish". In the middle is the change we add, magnified eight times so you can see it. On the right is the attacked image. It looks almost the same to us, but the model now answers "Shih-Tzu", the word the attacker chose. The change is small. Each color channel moves by at most sixteen out of two hundred fifty-five levels. This example was picked by a fixed rule, so it shows how the attack works, not how often it works.

## Slide 5: cdr

Content Disarm and Reconstruction, or CDR, is a security idea for untrusted files. Instead of trying to detect what is dangerous, the tool throws away the original file structure and builds a new, clean file from what you can see. Dangerzone does this by opening the file in a sandbox, turning it into plain pixels, and rebuilding it. Notice what it is designed for. It removes dangerous file content. It is not designed to remove small pixel changes that fool an AI model. So our question is whether its side effects might help anyway.

## Slide 6: question

So here is the central question. Can document sanitization protect a vision-language model against adversarial images? I break it into four parts. Does the tool reduce how often the attack works? Is it better than plain JPEG compression? What happens when the attacker knows the defense? And do the answers depend on how long the attacker optimizes? The third question turns out to matter most.

## Slide 7: pipeline

Here are the three paths an image can take before the model sees it. With no defense, the image goes straight in. With JPEG 50, we compress it with quality fifty. With Dangerzone, we first wrap the image in a PDF without any compression, then Dangerzone turns it into plain pixels, and only then does the model see it. I need to be careful about one detail. My first adapter silently compressed the image as a JPEG while building the PDF. I fixed that, and every Dangerzone number in this talk uses the lossless adapter.

## Slide 8: attackers

This is the most important idea in the talk. There are two kinds of attacker. The first is defense-unaware. This attacker builds the attacked image without knowing about any cleaning step, and then the image gets cleaned. Think of making a copy of a key without knowing the lock was replaced. The second is defense-aware. This attacker knows the cleaning step and builds the image so that it still works after cleaning. That is like testing the key on the new lock. A defense that only stops the first attacker has not been shown to be safe.

## Slide 9: setup

Here is the setup. The model is LLaVA 1.5. I used two hundred ImageNet images from twenty classes, ten per class. Each image has a target word that differs from its true class. The defenses are JPEG 50 and Dangerzone with the lossless adapter. I tested two budgets, eight and sixteen out of two hundred fifty-five. Both attackers get exactly five hundred optimization steps. An attack counts as successful only if the model's answer matches the target word exactly, after lowercasing and removing punctuation. Everything is scored through the real defense.

## Slide 10: attack

Now, how does the attack work? We repeat a loop five hundred times. Show the image to the model. Measure how far the answer is from the target word. Compute which direction of pixel changes would reduce that distance. Change every pixel a tiny bit in that direction. And stay inside the budget. That method is called PGD. The difficulty is that JPEG and Dangerzone block the gradient. So the attacker uses an approximation for the backward step, called BPDA. For JPEG, the forward pass uses the real codec. For Dangerzone, I fitted a simple linear surrogate. The surrogate only guides the optimization. Every final result is scored through the real Dangerzone.

## Slide 11: phase1

Let me explain why the first results were misleading. In the first phase, the attacker did not know the defense. With no defense, the attack worked on 21, 52, and 104 images out of 200 at the three budgets. After JPEG or Dangerzone, almost none worked. That looks like a perfect defense. But there were two problems. The attacker did not know the defense. And my first Dangerzone adapter included a hidden JPEG step, which alone removed nearly all of those attacks. So the good result could not be credited to Dangerzone. A good-looking result can still lead to a wrong conclusion.

## Slide 12: fair

Now, a fair comparison. My first version compared an adaptive attack with five hundred steps to an oblivious attack with only two hundred steps. That mixes two things: knowing the defense and having more steps. So I reran the oblivious attack with five hundred steps from scratch. This is a strong attacker. Without a defense, it succeeds on eighty-three percent of images at sixteen out of two hundred fifty-five. But through JPEG 50, it succeeds on none of the two hundred images, and through Dangerzone on one. The main results use five hundred steps against five hundred steps.

## Slide 13: main

This is the main result. Light bars are the attacker who ignores the defense. Dark bars are the attacker who knows it. Through JPEG 50, success goes from zero to eight and a half percent at the smaller budget, and from zero to twenty-one percent at the larger one. Through Dangerzone, success goes from half a percent to twenty-eight percent, and to seventy-three percent. To read that last number: for one hundred forty-six of the two hundred images, the real Dangerzone output made the model say the attacker's word. All six paired tests are significant after correction. One caution: the eight-and-a-half-point effect for JPEG is small. An attack that accounts for the defense succeeds substantially more often, under the conditions I tested.

## Slide 14: sure

A quick word on how sure we are. The tests are paired. Each image is used twice, once with each attacker, so every image is its own control. The exact McNemar test only looks at images where the two attackers gave different results. Next, intervals. For Dangerzone at the larger budget, success is seventy-three percent, and the ninety-five percent interval runs from about sixty-six to seventy-nine. Because I ran six tests, I used Holm correction so that a lucky result is less likely to count. But significance has limits. It says the effect is unlikely to be chance on these two hundred images. It does not say the effect is large, and it does not say it holds for other models.

## Slide 15: cdrvsjpeg

Does Dangerzone beat JPEG? In this experiment, the answer is no. Against the attacker who knows the defense, success through Dangerzone is higher than through JPEG 50 by nineteen and a half points at the smaller budget, and by fifty-two points at the larger one. Both differences are significant. But I cannot say that JPEG is always better than CDR. The two defenses are attacked with different approximations, and the attack on JPEG has not converged, as you will see next. The honest statement is narrower. With this attacker, and this budget, Dangerzone is easier to get past than JPEG 50.

## Slide 16: converge

What if the attacker keeps going? On a subset of one hundred images, through JPEG 50 at sixteen out of two hundred fifty-five, success is twenty-one percent after five hundred steps, twenty-seven after one thousand, and thirty-seven after two thousand. The dashed line counts an image if it ever succeeded at any checkpoint. The gap between the lines means some images succeed and are later lost. I had set a rule in advance. If success at two thousand steps beats five hundred steps by more than fifteen points, the five hundred step budget is not enough for a ranking claim. The gain is sixteen points, so the rule fires. Five hundred steps is a budget, not a limit. The Dangerzone arm of this study is still running.

## Slide 17: clean

What about normal, clean images? A defense should not break normal use. I measure three things. First, accuracy against an accepted set of answers: sixty-eight and a half percent with no defense, and the same with JPEG 50 or Dangerzone. Second, exact class-name accuracy, which is only about thirteen percent because the model says "dog" for most breeds. Third, preservation: how often the clean answer stays the same. JPEG 50 keeps ninety-two percent and Dangerzone ninety-three and a half. One limitation: I wrote the accepted-answer set after seeing the model's answers, and I disclose that.

## Slide 18: conclude

Let me separate what the experiments show from what they do not show. They show three things. An attack that knows the defense succeeds much more often, through both JPEG 50 and lossless Dangerzone. Under this attack, Dangerzone is easier to get past than JPEG 50. And the success rate depends on how long the attacker optimizes. They do not show that all CDR tools fail. They do not show that JPEG is always better. They do not cover every kind of prompt injection, and they are limited to one model, one task, and these attack settings. Several checks are still running or planned.

## Slide 19: takeaway

Here is the takeaway. Sanitizing an image is not the same as making an AI model robust to adversarial manipulation. If you build a system that filters images before a model sees them, do not treat that filter as a proven defense until you have tested it against an attacker who knows the filter. And this is not a criticism of Dangerzone. It was built for a different job. It is advice about how to evaluate defenses.

## Slide 20: questions

Thank you for listening. I am happy to take questions. I also have backup slides on the statistics, on how I checked the surrogate, and on which experiments are still running.

## Backup: a1

Backup slide on statistics. I used exact McNemar tests for paired outcomes, Newcombe intervals for the paired difference, and Holm correction across all six tests. The table shows each difference, its interval, and the adjusted p-value.

## Backup: a2

Backup slide on the surrogate. On held-out images, the surrogate matches the real Dangerzone output at about forty-eight decibels. Along the final perturbation, the real tool's response agrees with the surrogate with median cosine zero point nine nine three at the larger budget. The identity baseline gives about zero point seven eight. This does not prove the local gradients agree.

## Backup: a3

Backup slide on status. Finished: the five hundred step oblivious control, scoring through real Dangerzone, the matched-budget analysis, and the JPEG 50 convergence study. Still running or planned: checkpoint scoring through real JPEG 50, the Dangerzone convergence arm, restart and optimizer probes, the Dangerzone ablation, and a second model. None of these are in the results tables.

---
Main-talk word count: 1891. At 130 to 140 words per minute this is about 14 minutes.
