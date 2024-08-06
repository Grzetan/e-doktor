import { Injectable } from '@angular/core';
import { catchError, lastValueFrom, map, Observable, of } from 'rxjs';
import { environment } from 'src/environments/environment';
import { Response } from '../interfaces';
import { HttpClient } from '@angular/common/http';
import Swal from 'sweetalert2';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  constructor(private http: HttpClient) { }

  async logout(){
    return this.handleObservable(this.http.delete(environment.backend + "auth/logout"));
  }

  async login(email: string, password: string): Promise<Response>{
    return this.handleObservable(this.http.post(environment.backend + "auth/login", {email, password}));
  }

  async newDiagnose(): Promise<any>{
    return this.handleObservable(this.http.get(environment.backend + "chat/"))
  }

  async handleObservable(observable: Observable<any>){
    let promise = observable.pipe(
      map((e: any) => {
        return {
          valid: true,
          message: e
        } as Response;
      }),
      catchError(e => {
        return of({
          valid: false,
          message: e
        } as Response);
      })
    );

    return await this.getData(lastValueFrom(promise));
  }

  async getData(response: Promise<Response>){
    let result: Response = await response;

    if(!result.valid){
      console.log(result.message)
      Swal.fire({ toast: true, position: 'top-end', showConfirmButton: true, timer: 5000, timerProgressBar: true, title: result.message.statusText, text: result.message.error.detail, icon: 'error' })
      return undefined;
    }

    return result.message;
  }
}
