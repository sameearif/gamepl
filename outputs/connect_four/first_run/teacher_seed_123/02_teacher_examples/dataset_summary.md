# Connect Four teacher examples

- Training: 10,454 boards
- Validation: 2,258 boards
- Test: 2,233 boards

Positions come from independently seeded random/tactical games, not the neural teacher. Every teacher labels the same boards. Mirror images stay together. Duplicate boards are removed globally. The split is by board group, not by whole trajectory; related positions from one game may cross splits. This is a sampled distribution, not all Connect Four states.
