import { Component, OnInit, ElementRef, ViewChild } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { EngineOutput, Message, Property } from 'src/app/interfaces';
import { ApiService } from 'src/app/services/api.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-chat',
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss']
})
export class ChatComponent implements OnInit {
  @ViewChild('scrollContainer') private scrollContainer!: ElementRef;
  @ViewChild('messageInput') private messageInputRef!: ElementRef;
  interactionHash: string | null;
  message: string = "";
  messages: Message[] = [{ author: "AI", message: "Witaj, podaj swoje objawy" }];
  blockedInput: boolean = false;
  showLoading: boolean = false;
  accepted: boolean = false;
  isSidePanelOpen: boolean = false;
  engine_output: EngineOutput | undefined = undefined;

  constructor(private route: ActivatedRoute, private api: ApiService, private router: Router) { }

  async ngOnInit() {
    this.interactionHash = this.route.snapshot.paramMap.get('hash');
    if(!this.interactionHash){
      let res = await this.api.startChat()
      this.router.navigate([res.hash])
    }else{
      let res = await this.api.getMessages(this.interactionHash!)
      this.messages = this.messages.concat(res.messages)
      this.engine_output = res.engine_output;
      // this.engine_output!.symptoms = [{name: "goraczka", present: true, properties: [{name: "wysokosc", value: 39, type: "number"}]}]
      this.blockedInput = this.engine_output?.is_final || false;
    }
    this.scrollToBottom()
  }

  async ngAfterViewChecked(){
    this.scrollToBottom()
  }


  async sendMessage() {
    if(this.message == ""){
      return
    }
    this.messages.push({ author: "USER", message: this.message })
    this.blockedInput = true;
    this.showLoading = true;
    let res = await this.api.sendMessage(this.interactionHash!, this.message);;
    if (res) {
      if(res.output != ""){
        this.messages.push({ author: "AI", message: res.output });
      }
      this.engine_output = res.engine_output;
      this.blockedInput = this.engine_output?.is_final || false;
      this.showLoading = false;
    }
    this.scrollToBottom()
    this.message = "";
  }

  private scrollToBottom(): void {
    this.messageInputRef.nativeElement.focus();
    this.scrollContainer.nativeElement.scrollTop = this.scrollContainer.nativeElement.scrollHeight;
  }

  accept(){
    this.accepted = true;
  }

  toggleSidePanel(): void {
    this.isSidePanelOpen = !this.isSidePanelOpen;
  }

  getProperty(property: Property){
    console.log(property)
    if(typeof property.value === 'boolean'){
      return `${property.name} - ${property.value ? "tak" : "nie"}` 
    }

    if(typeof property.value === 'object'){
      return `${property.name}: ${property.value.join(", ")}` 
    }
    return `${property.name}: ${property.value}` 
  }

}
