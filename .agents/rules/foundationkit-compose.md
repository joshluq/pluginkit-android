---
trigger: glob
globs: "**/*.kt, **/*.kts"
---

# FoundationKit & Jetpack Compose Architecture Rules (Android)

All modern Android modules in KiloMenos (`KmSafe`) use `es.joshluq.foundationkit` as the architectural baseline for presentation and domain layers.

## 1. Presentation Pattern: `ScreenViewModel<State, Event, Effect>`
- **Package**: `es.joshluq.foundationkit.viewmodel.*`
- **Marker Interfaces**:
  - `UiState`: Immutable (`@Immutable`) Compose UI state snapshot.
  - `UiEvent`: User intents and UI events dispatched to the ViewModel.
  - `UiEffect`: One-off side effects (navigation, snackbars, system prompts).
- **ViewModel Contract**:
  ```kotlin
  @HiltViewModel
  class FeatureViewModel @Inject constructor(
      private val myUseCase: MyUseCase,
      private val logger: LoggerKit,
      savedStateHandle: SavedStateHandle
  ) : ScreenViewModel<FeatureState, FeatureEvent, FeatureEffect>() {

      override fun createInitialState(): FeatureState = FeatureState.Empty

      override fun handleEvent(event: FeatureEvent) {
          when (event) {
              is FeatureEvent.OnItemClicked -> {
                  updateState { copy(isLoading = true) }
                  launchEffect(FeatureEffect.NavigateToDetail(event.id))
              }
          }
      }
  }
  ```
- **Compose Coordinator (`FeatureRoute.kt`) vs. Pure UI (`FeatureScreen.kt`)**:
  - Observe state via `val state by viewModel.state.collectAsStateWithLifecycle()`.
  - Collect effects inside `LaunchedEffect(viewModel.effects) { viewModel.effects.collect { ... } }`.
  - Forward intents via `viewModel.sendEvent(event)`.
  - Keep `FeatureScreen.kt` 100% stateless (zero ViewModel references), using `CanvasKitTheme` tokens exclusively and `>= 48dp` touch targets.

## 2. Domain Pattern: `UseCase` & `FlowUseCase`
- **Package**: `es.joshluq.foundationkit.usecase.*`
- **Suspended Single Operation (`UseCase<Input, Output>`)**:
  ```kotlin
  interface DoSomethingUseCase : UseCase<DoSomethingUseCase.Input, DoSomethingUseCase.Output> {
      data class Input(val param: String) : UseCaseInput
      sealed interface Output : UseCaseOutput {
          data class Success(val data: String) : Output
      }
  }

  class DoSomethingUseCaseImpl @Inject constructor(
      private val repository: Repository
  ) : DoSomethingUseCase {
      override suspend fun invoke(input: DoSomethingUseCase.Input): Result<DoSomethingUseCase.Output> =
          runCatching {
              repository.execute(input.param)
              DoSomethingUseCase.Output.Success("Done")
          }
  }
  ```
- **Reactive Stream (`FlowUseCase<Input, Output>`)**:
  ```kotlin
  interface ObserveSomethingUseCase : FlowUseCase<ObserveSomethingUseCase.Input, ObserveSomethingUseCase.Output> {
      data class Input(val filter: String? = null) : UseCaseInput
      sealed interface Output : UseCaseOutput {
          data class Success(val items: List<Item>) : Output
      }
  }
  ```
- **Mandatory Hilt DI Binding**:
  - Bind every domain UseCase in `:core:infrastructure` `UseCaseModule.kt` via `@Binds`.
  - Never inject repositories directly into ViewModels; feature modules (`:feature:*`) depend only on `:core:domain`, `:core:ui`, and `:core:navigation`.
