package es.joshluq.pluginkit

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.animation.AnimatedContentTransitionScope
import androidx.compose.animation.ContentTransform
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.remember
import androidx.navigation3.ui.NavDisplay
import dagger.hilt.android.AndroidEntryPoint
import es.joshluq.pluginkit.navigation.Destination
import es.joshluq.pluginkit.navigation.ShowcaseEntryProvider
import es.joshluq.pluginkit.ui.theme.PluginkitTheme

private fun popSlideTransform(): ContentTransform =
    slideInHorizontally(initialOffsetX = { -it }) togetherWith
        slideOutHorizontally(targetOffsetX = { it })

private val PopSlideTransition: AnimatedContentTransitionScope<*>.() -> ContentTransform = {
    popSlideTransform()
}

private val PredictivePopSlideTransition: AnimatedContentTransitionScope<*>.(Int) -> ContentTransform = {
    popSlideTransform()
}

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        setContent {
            PluginkitTheme {
                val backstack = remember { mutableStateListOf<Destination>(Destination.Home) }
                val onBack: () -> Unit =
                    remember(backstack) {
                        { if (backstack.size > 1) backstack.removeAt(backstack.size - 1) }
                    }
                val entryProvider =
                    remember(backstack, onBack) {
                        ShowcaseEntryProvider(
                            onNavigateToDetails = { id -> backstack.add(Destination.Details(id)) },
                            onBack = onBack,
                        )
                    }

                NavDisplay(
                    backStack = backstack,
                    entryProvider = entryProvider,
                    onBack = onBack,
                    popTransitionSpec = PopSlideTransition,
                    predictivePopTransitionSpec = PredictivePopSlideTransition,
                )
            }
        }
    }
}
