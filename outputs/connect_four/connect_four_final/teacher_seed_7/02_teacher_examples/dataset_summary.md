# Connect Four teacher examples

- Training: 8,590 boards
- Validation: 1,836 boards
- Test: 1,840 boards

Positions come from independently seeded random/tactical games, not the neural teacher. Every teacher labels the same boards. Mirror images stay together. Duplicate boards are removed globally. The split is by board group, not by whole trajectory; related positions from one game may cross splits. This is a sampled distribution, not all Connect Four states.
