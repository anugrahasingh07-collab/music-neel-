import 'package:bloc/bloc.dart';
import 'package:equatable/equatable.dart';
import '../../../domain/entities/entities.dart';

abstract class AuthEvent extends Equatable {
  const AuthEvent();
  @override
  List<Object?> get props => [];
}

class AuthCheckStatusEvent extends AuthEvent {}

class AuthLoginEvent extends AuthEvent {
  final String username;
  final String password;
  const AuthLoginEvent({required this.username, required this.password});
  @override
  List<Object?> get props => [username, password];
}

class AuthRegisterEvent extends AuthEvent {
  final String username;
  final String? email;
  final String password;
  const AuthRegisterEvent({required this.username, this.email, required this.password});
  @override
  List<Object?> get props => [username, email, password];
}

class AuthLogoutEvent extends AuthEvent {}

class AuthConnectListenBrainzEvent extends AuthEvent {
  final String userToken;
  const AuthConnectListenBrainzEvent(this.userToken);
  @override
  List<Object?> get props => [userToken];
}

// ── States ────────────────────────────────────────────────────────────────────
abstract class AuthState extends Equatable {
  const AuthState();
  @override
  List<Object?> get props => [];
}

class AuthInitialState extends AuthState {}
class AuthLoadingState extends AuthState {}

class AuthAuthenticatedState extends AuthState {
  final AppUser user;
  final String token;
  const AuthAuthenticatedState({required this.user, required this.token});
  @override
  List<Object?> get props => [user, token];
}

class AuthUnauthenticatedState extends AuthState {}

class AuthErrorState extends AuthState {
  final String message;
  const AuthErrorState(this.message);
  @override
  List<Object?> get props => [message];
}

// ── BLoC ──────────────────────────────────────────────────────────────────────
class AuthBloc extends Bloc<AuthEvent, AuthState> {
  AuthBloc() : super(AuthInitialState()) {
    on<AuthCheckStatusEvent>(_onCheckStatus);
    on<AuthLoginEvent>(_onLogin);
    on<AuthRegisterEvent>(_onRegister);
    on<AuthLogoutEvent>(_onLogout);
    on<AuthConnectListenBrainzEvent>(_onConnectLB);
  }

  Future<void> _onCheckStatus(AuthCheckStatusEvent event, Emitter<AuthState> emit) async {
    // Check secure storage for saved token
    // In real implementation, inject SecureStorage and ApiClient
    emit(AuthUnauthenticatedState());
  }

  Future<void> _onLogin(AuthLoginEvent event, Emitter<AuthState> emit) async {
    emit(AuthLoadingState());
    try {
      // Inject and call AuthRepository
      // final result = await _authRepository.login(event.username, event.password);
      // emit(AuthAuthenticatedState(user: result.user, token: result.token));
      emit(AuthUnauthenticatedState()); // placeholder
    } catch (e) {
      emit(AuthErrorState(e.toString()));
    }
  }

  Future<void> _onRegister(AuthRegisterEvent event, Emitter<AuthState> emit) async {
    emit(AuthLoadingState());
    try {
      emit(AuthUnauthenticatedState()); // placeholder
    } catch (e) {
      emit(AuthErrorState(e.toString()));
    }
  }

  Future<void> _onLogout(AuthLogoutEvent event, Emitter<AuthState> emit) async {
    emit(AuthUnauthenticatedState());
  }

  Future<void> _onConnectLB(AuthConnectListenBrainzEvent event, Emitter<AuthState> emit) async {
    // Call API to link ListenBrainz token
  }
}
