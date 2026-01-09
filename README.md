# Incoherence

A simple tool for analyzing the semantic similarity of sentences within a prompt.

We use `BAAI/bge-large-en-v1.5` to get the cosine similarity between the embedding of each sentence in a prompt and the embedding of the entire prompt as a whole.

We also get an incremental similarity, which is the change in cosine similarity from adding that sentence to all previous sentences when compared to the entire prompt. The idea is that each sentence should build on the one before it. A negative value would be bad here.

It's hacked together and rough around the edges, but it might be helpful for you.

![Example Image](./example.png)

## Why do this?

The problem I am trying to solve with this is prompt observability. I can write something that accomplishes a task, but I have very little information about what each part is doing and what I could change to make it better.

Semantic similarity is not the same as "goodness". It's a single metric that might have some value, chasing a high number on this app won't magically make everything work.

This should be used mostly as a way to double check that the logic you are constructing within a prompt in natural language is all building in the same direction.

## setup and running

It's a little bit rought around the edges but you should hopefully be able to do something like:

```
npm install
npm run setup:python
npm run start
```

If that fails pls lemme know or put up an issue or pull request to fix it.

## eww prompts

Yeah I know, but I do believe that natural language problems should probably have natural language solutions.
