# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

- Initally only 4 test cases passed, 5 did not.
- We asked IBM Bob (in plan mode) to look at the requirements, and it read the code, and made a plan of action to solve all of them. 
- I looked at the plan step by step to ensure that it was targetting one error in each step
- The plan had 7 steps. Steps 1 to 5 each fixed one failing test. Step 6 changed the instructions for chat text, i.e, to keep all chats only for this usecase. Step 7 was the final check.
- I changed BOB to agent to let it perform action and asked it to execute the plan. 
- For each time it asked me approval, i checked which file it is going to edit, and if that is okay. I looked at the commands it woukd run on my windows machine, and googled them to ensure its safe as well, before pressing on allow. In this session, I didnt have to reject any.
- It asked me if images from ibm.com can be allowed, i cross checked with leon and decided against allowing any image.
- After each step, Bob ran the tests. The number of failing tests went 5, then 4, 3, 2, 1, and then 0.
- Finally, after the changes, all the test cases passed, and it showed me "9 passed in 0.02s"
